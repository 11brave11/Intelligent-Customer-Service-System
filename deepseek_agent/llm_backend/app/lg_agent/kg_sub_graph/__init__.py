import sys
import os
import zipfile
import importlib.abc
import importlib.machinery

_dir = os.path.dirname(os.path.abspath(__file__))
_zip_path = os.path.join(_dir, 'agentic_rag_agents.zip')

if os.path.exists(_zip_path):
    _prefix = 'app.lg_agent.kg_sub_graph.agentic_rag_agents'

    class _ZipPackageLoader(importlib.abc.Loader):
        def __init__(self, zip_path, fullname):
            self.zip_path = zip_path
            self.fullname = fullname

        def create_module(self, spec):
            return None

        def exec_module(self, module):
            rel = self.fullname[len(_prefix):]
            if rel.startswith('.'):
                rel = rel[1:]
            if not rel:
                return
            parts = rel.split('.')
            path = '/'.join(parts) + '.py'
            with zipfile.ZipFile(self.zip_path, 'r') as zf:
                try:
                    source = zf.read(path).decode('utf-8')
                except KeyError:
                    path = '/'.join(parts) + '/__init__.py'
                    try:
                        source = zf.read(path).decode('utf-8')
                    except KeyError:
                        return
            code = compile(source, path, 'exec')
            exec(code, module.__dict__)

    class _ZipPackageFinder(importlib.abc.MetaPathFinder):
        def find_spec(self, fullname, path, target=None):
            if not fullname.startswith(_prefix):
                return None
            rel = fullname[len(_prefix):]
            if rel.startswith('.'):
                rel = rel[1:]

            # Check if this is a package (directory with __init__.py or parent of submodules)
            with zipfile.ZipFile(_zip_path, 'r') as zf:
                names = zf.namelist()
            if not rel:
                is_pkg = True
            else:
                parts = rel.split('.')
                dir_prefix = '/'.join(parts) + '/'
                is_pkg = any(n.startswith(dir_prefix) for n in names)

            loader = _ZipPackageLoader(_zip_path, fullname)
            return importlib.machinery.ModuleSpec(fullname, loader, is_package=is_pkg)

    if not any(isinstance(f, _ZipPackageFinder) for f in sys.meta_path):
        sys.meta_path.insert(0, _ZipPackageFinder())
