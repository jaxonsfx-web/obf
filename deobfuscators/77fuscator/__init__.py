from deobfuscators.base import StubDeobfuscator

deobfuscator = StubDeobfuscator(
    family_id="77fuscator",
    family_name="77fuscator",
    notes="See docs/atlas/ for research notes. Pipeline not implemented yet.",
)


def deobfuscate(source: str, **options) -> str:
    return deobfuscator.deobfuscate(source, **options)
