//! Comparable copies of Python values: how `pz.Component` and `pz.memo` tell what changed.
//!
//! Every `view()` compares what each component and memoized function is drawn from with the last
//! time, so this runs thousands of times per message and is written in Rust.
//!
//! - `snapshot(value)`: a copy by content of containers and plain objects; callbacks by their code
//!   and the values they captured, widgets by identity (they never change). It raises
//!   `Uncomparable` for values whose changes can't be seen (a NumPy array, a native handle) or
//!   that are too big to be worth copying.
//! - `freeze(value)`: a hashable key: containers by content, the rest by value when it can be
//!   hashed and by identity when it can't.

use pyo3::create_exception;
use pyo3::exceptions::{PyException, PyTypeError, PyValueError};
use pyo3::ffi;
use pyo3::gc::{PyTraverseError, PyVisit};
use pyo3::intern;
use pyo3::prelude::*;
use pyo3::sync::PyOnceLock;
use pyo3::types::{
    PyBool, PyBytes, PyComplex, PyDict, PyFloat, PyFrozenSet, PyInt, PyList, PyRange, PySet,
    PyString, PyTuple, PyType,
};

create_exception!(
    _core,
    Uncomparable,
    PyException,
    "A value whose changes can't be seen (a NumPy array, a native handle, a huge object)."
);

/// How many values a snapshot may visit before the component gives up caching.
const BUDGET: usize = 5000;
/// How deep values may be nested (a list that holds itself has no end).
const DEPTH: usize = 200;

/// A key part that compares an object by identity (and keeps it alive).
#[pyclass(frozen, module = "pyzed._core")]
pub struct Identity {
    obj: Py<PyAny>,
}

#[pymethods]
impl Identity {
    #[new]
    fn new(obj: Py<PyAny>) -> Self {
        Self { obj }
    }

    fn __hash__(&self) -> isize {
        self.obj.as_ptr() as isize >> 4
    }

    fn __eq__(&self, other: &Bound<'_, PyAny>) -> bool {
        other
            .cast_exact::<Self>()
            .is_ok_and(|other| other.get().obj.is(&self.obj))
    }

    fn __traverse__(&self, visit: PyVisit<'_>) -> Result<(), PyTraverseError> {
        visit.call(&self.obj)
    }
}

/// The types of the `types` module (and `functools.partial`) that snapshots look into.
struct Types {
    function: Py<PyType>,
    method: Py<PyType>,
    builtin: Py<PyType>,
    module: Py<PyType>,
    partial: Py<PyType>,
}

impl Types {
    fn get(py: Python<'_>) -> PyResult<&'static Self> {
        static TYPES: PyOnceLock<Types> = PyOnceLock::new();
        TYPES.get_or_try_init(py, || {
            let types = py.import("types")?;
            let class = |module: &Bound<'_, PyModule>, name: &str| -> PyResult<Py<PyType>> {
                Ok(module.getattr(name)?.cast_into::<PyType>()?.unbind())
            };
            Ok(Self {
                function: class(&types, "FunctionType")?,
                method: class(&types, "MethodType")?,
                builtin: class(&types, "BuiltinFunctionType")?,
                module: class(&types, "ModuleType")?,
                partial: class(&py.import("functools")?, "partial")?,
            })
        })
    }
}

fn is_atom(v: &Bound<'_, PyAny>) -> bool {
    v.is_exact_instance_of::<PyString>()
        || v.is_exact_instance_of::<PyInt>()
        || v.is_exact_instance_of::<PyFloat>()
        || v.is_exact_instance_of::<PyBool>()
        || v.is_none()
        || v.is_exact_instance_of::<PyBytes>()
        || v.is_exact_instance_of::<PyComplex>()
        || v.is_exact_instance_of::<PyRange>()
}

/// Whether the type of `v` compares by value: it has a `__hash__` other than `object`'s.
fn hashes_by_value(v: &Bound<'_, PyAny>) -> bool {
    // SAFETY: both are valid types; since Python 3.10 PyType_GetSlot takes static ones too.
    unsafe {
        let hash = ffi::PyType_GetSlot(v.get_type().as_type_ptr(), ffi::Py_tp_hash);
        let object = ffi::PyType_GetSlot(&raw mut ffi::PyBaseObject_Type, ffi::Py_tp_hash);
        !hash.is_null() && hash != object
    }
}

/// `v` itself when it can be hashed, or a key that compares it by identity.
fn by_value_or_identity<'py>(v: &Bound<'py, PyAny>) -> PyResult<Bound<'py, PyAny>> {
    if is_atom(v) {
        return Ok(v.clone());
    }
    match v.hash() {
        Ok(_) => Ok(v.clone()),
        Err(err) if err.is_instance_of::<PyTypeError>(v.py()) => {
            Ok(Bound::new(v.py(), Identity::new(v.clone().unbind()))?.into_any())
        }
        Err(err) => Err(err),
    }
}

struct Snapshot<'py> {
    py: Python<'py>,
    types: &'static Types,
    left: usize,
    depth: usize,
    /// The objects being looked into (an object may hold itself).
    active: Vec<usize>,
}

impl<'py> Snapshot<'py> {
    fn uncomparable<T>() -> PyResult<T> {
        Err(Uncomparable::new_err(()))
    }

    /// A tuple that starts with `kind`, so a list never equals a tuple with the same contents.
    fn tagged(
        &self,
        kind: Bound<'py, PyAny>,
        rest: Vec<Bound<'py, PyAny>>,
    ) -> PyResult<Bound<'py, PyAny>> {
        let mut out = Vec::with_capacity(rest.len() + 1);
        out.push(kind);
        out.extend(rest);
        Ok(PyTuple::new(self.py, out)?.into_any())
    }

    fn take(&mut self, v: &Bound<'py, PyAny>) -> PyResult<Bound<'py, PyAny>> {
        if is_atom(v) {
            return Ok(v.clone());
        }
        if self.left == 0 || self.depth >= DEPTH {
            return Self::uncomparable();
        }
        self.left -= 1;
        self.depth += 1;
        let out = self.look_into(v);
        self.depth -= 1;
        out
    }

    fn look_into(&mut self, v: &Bound<'py, PyAny>) -> PyResult<Bound<'py, PyAny>> {
        let kind = v.get_type();
        if let Ok(list) = v.cast_exact::<PyList>() {
            let mut out = Vec::with_capacity(list.len() + 1);
            out.push(kind.into_any());
            for item in list {
                out.push(self.take(&item)?);
            }
            return Ok(PyTuple::new(self.py, out)?.into_any());
        }
        if let Ok(tuple) = v.cast_exact::<PyTuple>() {
            let mut out = Vec::with_capacity(tuple.len() + 1);
            out.push(kind.into_any());
            for item in tuple {
                out.push(self.take(&item)?);
            }
            return Ok(PyTuple::new(self.py, out)?.into_any());
        }
        if let Ok(dict) = v.cast_exact::<PyDict>() {
            let mut out = Vec::with_capacity(dict.len() * 2 + 1);
            out.push(kind.into_any());
            for (key, value) in dict {
                out.push(self.take(&key)?);
                out.push(self.take(&value)?);
            }
            return Ok(PyTuple::new(self.py, out)?.into_any());
        }
        if v.is_exact_instance_of::<crate::widget::Widget>()
            || v.is_instance_of::<PyType>()
            || kind.is(&self.types.module)
        {
            return Ok(v.clone());
        }
        if v.is_exact_instance_of::<PySet>() || v.is_exact_instance_of::<PyFrozenSet>() {
            let mut items = Vec::new();
            for item in v.try_iter()? {
                items.push(self.take(&item?)?);
            }
            let items = PyFrozenSet::new(self.py, items)?.into_any();
            return self.tagged(kind.into_any(), vec![items]);
        }
        if kind.is(&self.types.function) {
            return self.function(v, kind);
        }
        if kind.is(&self.types.method) {
            let rest = vec![
                by_value_or_identity(&v.getattr(intern!(self.py, "__self__"))?)?,
                v.getattr(intern!(self.py, "__func__"))?,
            ];
            return self.tagged(kind.into_any(), rest);
        }
        if kind.is(&self.types.partial) {
            let mut rest = vec![self.take(&v.getattr(intern!(self.py, "func"))?)?];
            let mut args = Vec::new();
            for arg in v.getattr(intern!(self.py, "args"))?.try_iter()? {
                args.push(by_value_or_identity(&arg?)?);
            }
            rest.push(PyTuple::new(self.py, args)?.into_any());
            for (key, value) in v.getattr(intern!(self.py, "keywords"))?.cast::<PyDict>()? {
                rest.push(key);
                rest.push(by_value_or_identity(&value)?);
            }
            return self.tagged(kind.into_any(), rest);
        }
        if hashes_by_value(v) {
            // compared by value (an enum, a frozen dataclass, a Path...)
            match v.hash() {
                Ok(_) => return Ok(v.clone()),
                // say, a frozen dataclass holding a list: look inside
                Err(err) if err.is_instance_of::<PyTypeError>(self.py) => {}
                Err(err) => return Err(err),
            }
        }
        let attrs = v.getattr_opt(intern!(self.py, "__dict__"))?;
        let attrs = attrs.as_ref().and_then(|a| a.cast_exact::<PyDict>().ok());
        if v.is_instance_of::<PyList>()
            || v.is_instance_of::<PyTuple>()
            || v.is_instance_of::<PyDict>()
            || v.is_instance_of::<PySet>()
            || v.is_instance_of::<PyFrozenSet>()
        {
            // a class of your own over a container (or an OrderedDict): what it holds and its attributes
            let mut rest = vec![self.contents(v)?];
            if let Some(attrs) = attrs {
                rest.push(self.object(v, attrs, kind.clone())?);
            }
            return self.tagged(kind.into_any(), rest);
        }
        if let Some(attrs) = attrs {
            return self.object(v, attrs, kind);
        }
        if kind.is(&self.types.builtin) {
            return by_value_or_identity(v);
        }
        Self::uncomparable()
    }

    /// What a subclass of a built-in container holds.
    fn contents(&mut self, v: &Bound<'py, PyAny>) -> PyResult<Bound<'py, PyAny>> {
        let mut out = Vec::new();
        if let Ok(dict) = v.cast::<PyDict>() {
            for (key, value) in dict {
                out.push(self.take(&key)?);
                out.push(self.take(&value)?);
            }
        } else {
            for item in v.try_iter()? {
                out.push(self.take(&item?)?);
            }
            if v.is_instance_of::<PySet>() || v.is_instance_of::<PyFrozenSet>() {
                return Ok(PyFrozenSet::new(self.py, out)?.into_any());
            }
        }
        Ok(PyTuple::new(self.py, out)?.into_any())
    }

    /// A function: its code and the values it captured.
    fn function(
        &mut self,
        v: &Bound<'py, PyAny>,
        kind: Bound<'py, PyType>,
    ) -> PyResult<Bound<'py, PyAny>> {
        let mut rest = vec![v.getattr(intern!(self.py, "__code__"))?];
        let closure = v.getattr(intern!(self.py, "__closure__"))?;
        if let Ok(cells) = closure.cast::<PyTuple>() {
            for cell in cells {
                rest.push(match cell.getattr(intern!(self.py, "cell_contents")) {
                    Ok(value) => by_value_or_identity(&value)?,
                    // not assigned yet
                    Err(err) if err.is_instance_of::<PyValueError>(self.py) => {
                        self.py.get_type::<Uncomparable>().into_any()
                    }
                    Err(err) => return Err(err),
                });
            }
        }
        rest.push(by_value_or_identity(
            &v.getattr(intern!(self.py, "__defaults__"))?,
        )?);
        rest.push(by_value_or_identity(
            &v.getattr(intern!(self.py, "__kwdefaults__"))?,
        )?);
        self.tagged(kind.into_any(), rest)
    }

    /// A plain object: its attributes, except those Pyzed keeps in it.
    fn object(
        &mut self,
        v: &Bound<'py, PyAny>,
        attrs: &Bound<'py, PyDict>,
        kind: Bound<'py, PyType>,
    ) -> PyResult<Bound<'py, PyAny>> {
        let id = v.as_ptr() as usize;
        if self.active.contains(&id) {
            return Ok(("cycle", id).into_pyobject(self.py)?.into_any());
        }
        self.active.push(id);
        let out = self.attributes(attrs, kind.into_any());
        self.active.pop();
        out
    }

    fn attributes(
        &mut self,
        attrs: &Bound<'py, PyDict>,
        kind: Bound<'py, PyAny>,
    ) -> PyResult<Bound<'py, PyAny>> {
        let mut out = Vec::with_capacity(attrs.len() * 2 + 1);
        out.push(kind);
        for (key, value) in attrs {
            let own = key
                .cast::<PyString>()
                .is_ok_and(|key| key.to_cow().is_ok_and(|key| key.starts_with("_pyzed")));
            if !own {
                out.push(key);
                out.push(self.take(&value)?);
            }
        }
        Ok(PyTuple::new(self.py, out)?.into_any())
    }
}

/// A comparable copy of `value`: equal snapshots mean nothing a render reads changed.
#[pyfunction]
pub fn snapshot<'py>(value: &Bound<'py, PyAny>) -> PyResult<Bound<'py, PyAny>> {
    Snapshot {
        py: value.py(),
        types: Types::get(value.py())?,
        left: BUDGET,
        depth: 0,
        active: Vec::new(),
    }
    .take(value)
}

/// A comparable copy of the attributes of `obj` (a component's props and state), without the ones
/// Pyzed keeps in it (`_pyzed...`).
#[pyfunction]
pub fn snapshot_state<'py>(obj: &Bound<'py, PyAny>) -> PyResult<Bound<'py, PyAny>> {
    let py = obj.py();
    let attrs = obj.getattr(intern!(py, "__dict__"))?;
    Snapshot {
        py,
        types: Types::get(py)?,
        left: BUDGET,
        depth: 0,
        active: Vec::new(),
    }
    .attributes(attrs.cast::<PyDict>()?, py.None().into_bound(py))
}

/// A hashable key for `value`: lists, tuples, dicts and sets by content; anything else by value
/// when it can be hashed, by identity when it can't.
#[pyfunction]
pub fn freeze<'py>(value: &Bound<'py, PyAny>) -> PyResult<Bound<'py, PyAny>> {
    freeze_at(value, 0)
}

fn freeze_at<'py>(value: &Bound<'py, PyAny>, depth: usize) -> PyResult<Bound<'py, PyAny>> {
    if is_atom(value) {
        return Ok(value.clone());
    }
    if depth >= DEPTH {
        return Err(PyValueError::new_err(
            "an argument of a memoized function is nested too deep (does it hold itself?)",
        ));
    }
    let py = value.py();
    let mut out: Vec<Bound<'py, PyAny>>;
    if let Ok(list) = value.cast::<PyList>() {
        out = Vec::with_capacity(list.len() + 1);
        out.push(value.get_type().into_any());
        for item in list {
            out.push(freeze_at(&item, depth + 1)?);
        }
    } else if let Ok(tuple) = value.cast::<PyTuple>() {
        out = Vec::with_capacity(tuple.len() + 1);
        out.push(value.get_type().into_any());
        for item in tuple {
            out.push(freeze_at(&item, depth + 1)?);
        }
    } else if let Ok(dict) = value.cast::<PyDict>() {
        out = Vec::with_capacity(dict.len() * 2 + 1);
        out.push(intern!(py, "dict").clone().into_any());
        for (key, item) in dict {
            out.push(freeze_at(&key, depth + 1)?);
            out.push(freeze_at(&item, depth + 1)?);
        }
    } else if value.is_instance_of::<PySet>() || value.is_instance_of::<PyFrozenSet>() {
        let mut items = Vec::new();
        for item in value.try_iter()? {
            items.push(freeze_at(&item?, depth + 1)?);
        }
        out = vec![
            intern!(py, "set").clone().into_any(),
            PyFrozenSet::new(py, items)?.into_any(),
        ];
    } else {
        return by_value_or_identity(value);
    }
    Ok(PyTuple::new(py, out)?.into_any())
}
