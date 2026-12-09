using System;
using System.Diagnostics;
using System.Collections.Generic;

public static class PsiGrid {
    static int[] BasePrimes(int limit) {
        var s = new bool[limit + 1];
        for (int i = 2; i <= limit; i++) s[i] = true;
        for (int i = 2; (long)i * i <= limit; i++) if (s[i])
            for (long j = (long)i * i; j <= limit; j += i) s[j] = false;
        var list = new List<int>();
        for (int i = 2; i <= limit; i++) if (s[i]) list.Add(i);
        return list.ToArray();
    }

    // returns sums[q][a] = psi(x;q,a) over primes and prime powers in [lo,hi)
    public static double[][] Window(long lo, long hi, int[] qs) {
        int nq = qs.Length;
        var sums = new double[nq][];
        for (int i = 0; i < nq; i++) sums[i] = new double[qs[i]];
        var bp = BasePrimes(1000000);
        int W = 1 << 22;
        var composite = new bool[W];
        for (long s = lo; s < hi; s += W) {
            int len = (int)Math.Min(W, hi - s);
            Array.Clear(composite, 0, len);
            foreach (int p in bp) {
                long pp = (long)p * p;
                if (pp >= s + len) break;
                long start = pp > s ? pp : ((s + p - 1) / p) * p;
                for (long m = start; m < s + len; m += p) composite[m - s] = true;
            }
            for (int i = 0; i < len; i++) {
                if (composite[i]) continue;
                long n = s + i;
                if (n < 2) continue;
                bool isPrime = n <= 1000000 || true; // base primes mark all composites <=1e12
                if (!isPrime) continue;
                double lp = Math.Log((double)n);
                for (int k = 0; k < nq; k++) {
                    int q = qs[k];
                    sums[k][(int)(n % q)] += lp;
                }
            }
        }
        // prime powers p^e, e>=2, p prime (p <= 1e6 for numbers <= 1e12)
        foreach (int p in bp) {
            long pe = (long)p * p;
            double lp = Math.Log((double)p);
            while (pe < hi) {
                if (pe >= lo) {
                    for (int k = 0; k < nq; k++) {
                        int q = qs[k];
                        sums[k][(int)(pe % q)] += lp;
                    }
                }
                if (pe > 1000000000000L / p) break;
                pe *= p;
            }
        }
        return sums;
    }
}
