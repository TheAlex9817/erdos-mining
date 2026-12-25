import java.io.*;
import java.math.BigInteger;
import java.nio.file.*;
import java.util.*;

/**
 * Independent Java verifier for Erdős #479 strict negative-k witnesses.
 * Input TSV: k<TAB>n[<TAB>...] with k negative and n positive decimal.
 * Checks: n > |k| and 2^n mod n == n - |k|, using java.math.BigInteger.modPow.
 */
public class VerifyWitnesses {
    public static void main(String[] args) throws Exception {
        if (args.length < 1) {
            System.err.println("usage: java VerifyWitnesses file.tsv");
            System.exit(2);
        }
        List<String> lines = Files.readAllLines(Paths.get(args[0]));
        int checked = 0, negativeControls = 0;
        for (String line : lines) {
            if (line.isBlank() || line.startsWith("#") || line.startsWith("k\t")) continue;
            String[] a = line.split("\t");
            if (a.length < 2) throw new IllegalArgumentException("bad row: " + line);
            long k = Long.parseLong(a[0]);
            if (k >= 0) throw new IllegalArgumentException("non-negative k: " + k);
            long m = -k;
            BigInteger n = new BigInteger(a[1]);
            BigInteger nn = BigInteger.valueOf(m);
            if (n.compareTo(nn) <= 0) throw new IllegalArgumentException("not strict: " + line);
            if (n.compareTo(new BigInteger("80000000000")) <= 0)
                throw new IllegalArgumentException("n <= 8e10: " + line);
            BigInteger res = BigInteger.TWO.modPow(n, n);
            BigInteger expected = n.subtract(nn);
            if (!res.equals(expected))
                throw new IllegalArgumentException("residue fail: " + line + " got " + res);
            // negative control: k-1 (i.e. m+1) must fail at the same n
            BigInteger wrong = n.subtract(BigInteger.valueOf(m + 1));
            if (res.equals(wrong))
                throw new IllegalStateException("negative control failed: " + line);
            checked++;
            negativeControls++;
        }
        if (checked == 0) throw new IllegalStateException("no witnesses checked");
        System.out.println("JAVA_VERIFICATION_OK checked=" + checked +
                           " negative_controls=" + negativeControls);
    }
}
