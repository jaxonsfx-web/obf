from deobfuscators.base import StubDeobfuscator

deobfuscator = StubDeobfuscator(
    family_id="jayfuscator",
    family_name="JayFuscator",
    notes="See docs/atlas/ for research notes. Pipeline not implemented yet.",
)


def deobfuscate(source: str, **options) -> str:
    return deobfuscator.deobfuscate(source, **options)
