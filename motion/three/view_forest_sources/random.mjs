// Adapted from askalice/threejs-worldgen packages/scatter at bccac76b2ff038ca6e98fc974207e9eb6ecba26b. Apache-2.0; changes: TS annotations stripped for native browser JS. Copyright notices and Apache license retained.
export function hash(a, b, c = 0) {
  let h = Math.imul(a | 0, 0x27d4eb2d) ^ Math.imul(b | 0, 0x165667b1) ^ Math.imul(c | 0, 0x9e3779b1)
  h = Math.imul(h ^ (h >>> 15), 0x85ebca6b)
  h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35)
  return (h ^ (h >>> 16)) >>> 0
}

/** Hashes a string (FNV-1a) into an unsigned 32-bit integer, e.g. to derive a seed from a layer name. */
