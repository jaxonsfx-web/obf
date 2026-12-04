from deobfuscators.base import StubDeobfuscator

deobfuscator = StubDeobfuscator(
    family_id="prometheus",
    family_name="Prometheus",
    notes="See docs/atlas/ for research notes. Pipeline not implemented yet.",
)


def deobfuscate(source: str, **options) -> str:
    return deobfuscator.deobfuscate(source, **options)
