from deobfuscators.base import StubDeobfuscator

deobfuscator = StubDeobfuscator(
    family_id="luraph",
    family_name="Luraph",
    notes="See docs/atlas/Luraph Overview.md and Luraph v15 VM Internals",
)


def deobfuscate(source: str, **options) -> str:
    return deobfuscator.deobfuscate(source, **options)
