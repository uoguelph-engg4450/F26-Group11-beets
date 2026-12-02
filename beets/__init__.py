from __future__ import annotations

import os
from sys import stderr
from typing import TYPE_CHECKING, Any

import confuse

from .util.deprecation import deprecate_imports

if TYPE_CHECKING:
    from .logging import Logger

__version__ = "2.14.1"
__author__ = "Adrian Sampson <adrian@radbox.org>"


def __getattr__(name: str) -> Any:
    """Handle deprecated imports."""
    return deprecate_imports(
        __name__, {"art": "beetsplug._utils", "vfs": "beetsplug._utils"}, name
    )


class IncludeLazyConfig(confuse.LazyConfig):
    """A version of Confuse's LazyConfig that also merges in data from
    YAML files specified in an `include` setting.
    """

    def read(self, user: bool = True, defaults: bool = True) -> None:
        super().read(user, defaults)

        try:
            for view in self["include"].sequence():
                self.set_file(view.as_filename())
        except confuse.NotFoundError:
            pass
        except confuse.ConfigReadError as err:
            stderr.write(f"configuration `import` failed: {err.reason}")

    def relative_path_base(self, source: confuse.ConfigSource) -> str | None:
        """Return the directory that relative paths from `source` resolve
        from by default, or None if `source` was not read from a file."""
        filename = getattr(source, "filename", None)
        if not filename:
            return None
        if getattr(source, "base_for_paths", False):
            return os.path.dirname(os.path.abspath(filename))
        return self.config_dir()

    def log_sources(self, log: Logger) -> None:
        """Log all configuration sources in priority order."""

        log.debug("configuration sources (highest → lowest priority):")
        # skip first source as it is always the root source/empty
        for source in self.sources[1:]:
            name = type(source).__name__
            base = self.relative_path_base(source)
            if base is None:
                log.debug("{} {}", name, getattr(source, "filename", "") or "")
            else:
                log.debug(
                    "{} {} (relative paths from {}; templates may override)",
                    name,
                    source.filename,
                    base,
                )


config = IncludeLazyConfig("beets", __name__)
