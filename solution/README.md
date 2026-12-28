# Why the reference works

Store one pair of integer masses per score. An update adds the weight to
one component. A merge adds both components for each score in the source.
There is no row-level history and no need to compare workers' scalar AUCs.

For a score s write p(s) and n(s) for its two masses. Immediately before
processing s in ascending order, the accumulator below equals the negative
mass at scores strictly less than s. Each positive at s earns two units
against those negatives, one against the tied mass n(s), and zero against
all higher scores. The added credit is therefore

    p(s) × (2 × below + n(s))

Only after adding that term does n(s) enter below. Each pair is counted
exactly once at its positive score. At the end the denominator is twice
the product of the class totals. An empty class gives no defined answer.
Python integers keep both quantities exact.

Addition of score buckets is associative and commutative. The reference
stores immutable pairs and replaces each entry on merge. Distinct workers
cannot share a mutable bucket. Self-merge updates values without changing
the key set, so each bucket doubles exactly once. Doubling both classes
multiplies both outputs by four. Reset clears the table.

For m new rows and k retained scores, expected update time is O(m), merge
time is O(k of the source) and a read takes O(k log k) time and O(k) scratch
space. Persistent storage uses O(k) buckets. These are operation counts
under ordinary dictionary behavior. Arbitrary precision arithmetic also
depends on operand size. A wide score range reduces the compression benefit
but still avoids explicit enumeration of all pairs.
