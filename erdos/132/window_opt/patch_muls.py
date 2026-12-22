# 64x64->128 multiplies for isq (every operand fits in int64, see lensc_opt3.c).
src = open('lensc_opt.c').read()
old = '''static inline Iv isq(Iv a) {
    if (a.lo >= 0) return iv(ifloordiv(a.lo * a.lo, D), iceildiv(a.hi * a.hi, D));
    if (a.hi <= 0) return iv(ifloordiv(a.hi * a.hi, D), iceildiv(a.lo * a.lo, D));
    i128 m1 = a.lo * a.lo, m2 = a.hi * a.hi;
    i128 m = m1 > m2 ? m1 : m2;
    return iv(0, iceildiv(m, D));
}'''
new = '''/* All coordinates, differences and squared distances in this engine are
   bounded by D = 2^60 in absolute value, so both factors fit in int64 and
   a single 64x64->128 multiply is exact (and much cheaper than the generic
   128x128 product). */
static inline i128 muls(i128 a, i128 b) {
    return (i128)(int64_t)a * (i128)(int64_t)b;
}
static inline Iv isq(Iv a) {
    if (a.lo >= 0) return iv(ifloordiv(muls(a.lo, a.lo), D), iceildiv(muls(a.hi, a.hi), D));
    if (a.hi <= 0) return iv(ifloordiv(muls(a.hi, a.hi), D), iceildiv(muls(a.lo, a.lo), D));
    i128 m1 = muls(a.lo, a.lo), m2 = muls(a.hi, a.hi);
    i128 m = m1 > m2 ? m1 : m2;
    return iv(0, iceildiv(m, D));
}'''
assert src.count(old) == 1
open('lensc_muls.c', 'w').write(src.replace(old, new))
print('wrote lensc_muls.c')
