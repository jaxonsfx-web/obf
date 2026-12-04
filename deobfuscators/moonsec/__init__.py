from deobfuscators.base import StubDeobfuscator

deobfuscator = StubDeobfuscator(
    family_id="moonsec",
    family_name="MoonSec V3",
    notes="See docs/atlas/MoonSec (V3).md and MoonSec V3 Deobfuscator Source Deep-Dive.md",
)


def deobfuscate(source: str, **options) -> str:
    return deobfuscator.deobfuscate(source, **options)
