from __future__ import annotations

import pytest

from packaging.utils import NormalizedName
from poetry.core.packages.dependency import Dependency
from poetry.core.packages.package import Package

from poetry_plugin_export.walker import DependencyWalkerError
from poetry_plugin_export.walker import walk_dependencies


def test_walk_dependencies_multiple_versions_when_latest_is_not_compatible() -> None:
    with pytest.raises(DependencyWalkerError):
        walk_dependencies(
            dependencies=[
                Dependency("grpcio", ">=1.42.0"),
                Dependency("grpcio", ">=1.42.0,<=1.49.1"),
                Dependency("grpcio", ">=1.47.0,<2.0dev"),
            ],
            packages_by_name={
                "grpcio": [Package("grpcio", "1.51.3"), Package("grpcio", "1.49.1")]
            },
            root_package_name=NormalizedName("package-name"),
        )


def test_walk_dependencies_respects_explicit_package_sources() -> None:
    public = Package("foo", "1.0")
    local = Package(
        "foo",
        "1.0+gpu",
        source_type="legacy",
        source_url="https://example.org/simple",
        source_reference="vendor",
    )
    cpu = Dependency("foo", "1.0")
    cpu.source_name = "PyPI"
    cpu.marker = "platform_machine == 'x86_64'"
    gpu = Dependency("foo", "1.0+gpu")
    gpu.source_name = "vendor"
    gpu.marker = "platform_machine == 'aarch64'"

    result = walk_dependencies(
        dependencies=[gpu, cpu],
        packages_by_name={"foo": [local, public]},
        root_package_name=NormalizedName("package-name"),
    )

    assert result[public].marker == cpu.marker
    assert result[local].marker == gpu.marker
