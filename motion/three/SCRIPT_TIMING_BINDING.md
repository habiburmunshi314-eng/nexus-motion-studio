# Absolute cue-clock binding (dormant)
Independent data-only contract for a future measured audio/caption pipeline.
A script's default two-second action timing is an intent, not actual
voice or audio evidence. If a caller has measured cue windows from a
real narration, this adapter binds exact caption SHA-256 and original
script/audio hashes, rounds absolute millisecond boundaries once to a
30 FPS clock, and recompiles the same immutable world/cast/pose/camera.
No gap, overlapping or missing cues, wrong caption, rounding collapse,
explicit-duration contradiction, implausible speed, or teleport is allowed.
The caption text, actor identity, world seed and original initial props
remain unchanged. Only shot/action tick counts change. Walking/turning
camera movement speed bounds are checked; the native source animation
still needs actual root/contact and visual proof.

Call `bind_cue_clock(script, timing)` with version
`script-intent-cue-clock-v1`, exact source_script_sha256, audio_sha256,
audio_duration_ms, and ordered cue rows {shot_id, caption_sha256,
start_ms, end_ms}. Timing must cover the entire narration from first
millisecond to last. Explicit action durations in recognized script
captions cannot be silently contradicted. Real measured cue derivation,
audio hash verification, speech recognition, punctuation/phrase detection
and native motion retiming are external obligations, not performed here.
The returned actual_audio_or_asr_verified and native_render_authorized
are false even when structural binding succeeds.

Seven original synthetic tests exercise exact clock rounding, multiworld
revisits, Roman and English explicit timing, short/long motion, wrong
hashes/gaps/overlap/missing cues, determinism and unchanged original
pose/camera. No audio/media generation, external APIs or production hooks.
