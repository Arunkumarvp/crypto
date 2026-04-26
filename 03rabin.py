# Rabin Cryptosystem
# 🔐 RABIN CRYPTOSYSTEM – OVERVIEW
# Rabin cryptosystem is a public-key cryptosystem based on the difficulty of factoring.
# Security relies on: Hard problem of factoring n = p × q (where p ≡ q ≡ 3 mod 4)
#
# Key Properties:
#   • Encryption: C = M² mod n (simple squaring operation)
#   • Decryption: M = ±√C mod n (four possible plaintexts)
#   • Security: Equivalent to factoring problem
#   • Efficiency: Faster encryption than RSA
#
# ⚙️ KEY GENERATION
# 1. Choose two large primes p and q where p ≡ 3 (mod 4) and q ≡ 3 (mod 4)
# 2. Compute: n = p × q
# 3. Public Key: n
# 4. Private Key: (p, q)

class Rabin:
   
    def __init__(self, p, q):
        # INITIALIZATION - Step 1 of Setup
        # Theory: Initialize with two primes p and q
        # Compute n = p × q
        # For security: p ≡ 3 (mod 4) and q ≡ 3 (mod 4)
        #
        # WHY p ≡ 3 (mod 4) constraint matters:
        #   • This constraint ensures that every quadratic residue modulo p has
        #     exactly one square root in the range [0, p)
        #   • This makes the math work cleanly—without it, computing square roots
        #     becomes much harder and requires expensive Tonelli-Shanks algorithm
        #   • With this constraint, we can compute: r = C^((p+1)/4) mod p
        #
        # Example: If p = 7, q = 11 (both ≡ 3 mod 4), then n = 77
        #
        # PUBLIC KEY: n (published to everyone)
        # PRIVATE KEY: (p, q) (kept secret)
        self.p = p
        self.q = q
        self.n = p * q
    
    def encrypt(self, m):
        # 🔒 ENCRYPTION: C = M² mod n
        #
        # Theory: C = M² mod n
        # Simple operation: just square the message modulo n
        #
        # Why it's secure:
        #   • Finding M given C requires computing square roots modulo n
        #   • Computing square roots modulo n is computationally equivalent to factoring n
        #   • This is the HARD PROBLEM that provides security
        #   • Adversary knows: C, n
        #   • Adversary doesn't know: p, q (and cannot compute square roots efficiently)
        #
        # Example: Message M = 10, n = 77
        #   C = 10² mod 77 = 100 mod 77 = 23
        #
        # Public operation using only public key n
        # Takes plaintext M and returns ciphertext C
        return pow(m, 2, self.n)
    
    def decrypt(self, c):
        # 🔓 DECRYPTION: M = ±√C mod n
        #
        # CORE ALGORITHM - This is where the cryptography magic happens!
        #
        # Theory: 
        #   1. Compute square roots modulo p: r_p ≡ C^((p+1)/4) (mod p)
        #   2. Compute square roots modulo q: r_q ≡ C^((q+1)/4) (mod q)
        #   3. Use Chinese Remainder Theorem (CRT) to combine results
        #   4. Returns 4 possible plaintexts (ambiguity problem)
        #
        # Step 1: Why does r_p = C^((p+1)/4) mod p compute square root?
        #   • Since p ≡ 3 (mod 4), we have (p+1)/4 is an integer
        #   • Math property: C^((p+1)/4) ≡ ±√C (mod p)
        #   • This is a shortcut! Avoids expensive algorithms like Tonelli-Shanks
        #   • This ONLY works because p ≡ 3 (mod 4)
        #
        # Step 2: Same computation for the other prime q
        #
        # Step 3 & 4: THE AMBIGUITY PROBLEM
        #   • Since C² ≡ (-C)² (mod n), there are 4 possible square roots:
        #     m₁ = √C
        #     m₂ = n - √C = -√C mod n
        #     m₃ = another root (combined from ±r_p, ±r_q)
        #     m₄ = another root
        #   • Each combination of (±r_p, ±r_q) yields a different plaintext
        #   • The 2×2 combinations lead to 4 possible plaintexts
        #
        # Why 4 solutions?
        #   • Both +r_p and -r_p (mod p) satisfy: (+r_p)² ≡ (-r_p)² ≡ C (mod p)
        #   • Both +r_q and -r_q (mod q) satisfy: (+r_q)² ≡ (-r_q)² ≡ C (mod q)
        #   • By CRT: 2 choices for p × 2 choices for q = 4 total combinations
        #
        # Receiver must determine which one is correct (usually by checking
        # which one is meaningful—like valid plaintext format, or using redundancy)
        #
        # Example: p = 7, q = 11, n = 77, C = 23
        #   r_p = 23^((7+1)/4) mod 7 = 23² mod 7 = 4
        #   r_q = 23^((11+1)/4) mod 11 = 23³ mod 11 = 1
        #   Four candidates m1, m2, m3, m4 are computed from (±r_p, ±r_q)
        
        r_p = pow(c, (self.p + 1) // 4, self.p)
        r_q = pow(c, (self.q + 1) // 4, self.q)
        
        # Combine results using CRT to get four possible plaintexts
        # Each combination of ±r_p and ±r_q gives a different result
        m1 = self.crt(r_p, r_q, self.p, self.q)
        m2 = self.crt(r_p, (-r_q) % self.q, self.p, self.q)
        m3 = self.crt((-r_p) % self.p, r_q, self.p, self.q)
        m4 = self.crt((-r_p) % self.p, (-r_q) % self.q, self.p, self.q)
        
        return m1, m2, m3, m4
    
    def crt(self, r_p, r_q, p, q):
        # 🔄 CHINESE REMAINDER THEOREM (CRT)
        #
        # Purpose: Converts solutions modulo p and q into a solution modulo n = p×q
        #
        # Theory:
        #   Given:
        #     • x ≡ r_p (mod p)
        #     • x ≡ r_q (mod q)
        #   Find: x mod n where n = p × q
        #
        # Formula:
        #   M ≡ r_p × q × (q⁻¹ mod p) + r_q × p × (p⁻¹ mod q) (mod n)
        #
        # How it works step-by-step:
        #   1. Compute q⁻¹ mod p (modular inverse of q modulo p)
        #      This is a value where: q × (q⁻¹) ≡ 1 (mod p)
        #
        #   2. First term: r_p × q × (q⁻¹ mod p)
        #      • This contributes r_p to the solution modulo p
        #      • And contributes 0 to the solution modulo q
        #      • Because q ≡ 0 (mod q), so this whole term ≡ 0 (mod q)
        #
        #   3. Second term: r_q × p × (p⁻¹ mod q)
        #      • This contributes r_q to the solution modulo q
        #      • And contributes 0 to the solution modulo p
        #      • Because p ≡ 0 (mod p), so this whole term ≡ 0 (mod p)
        #
        #   4. Adding them together gives a value that satisfies both congruences
        #
        # Example: r_p = 3, r_q = 5, p = 7, q = 11, n = 77
        #   q⁻¹ mod p = 11⁻¹ mod 7 = 2 (verify: 11×2 = 22 ≡ 1 mod 7 ✓)
        #   p⁻¹ mod q = 7⁻¹ mod 11 = 8 (verify: 7×8 = 56 ≡ 1 mod 11 ✓)
        #   M = (3 × 11 × 2 + 5 × 7 × 8) mod 77
        #   M = (66 + 280) mod 77 = 346 mod 77 = 38
        #   Verify: 38 mod 7 = 3 ✓ and 38 mod 11 = 5 ✓
        #
        # Why this matters:
        #   • CRT is the "bridge" that combines solutions from the easy subproblems
        #     (computing square roots mod p and mod q)
        #   • Without knowing p and q, an attacker cannot use CRT
        #   • This is why factoring n = p×q breaks the system
        
        n = p * q
        m = (r_p * q * pow(q, -1, p) + r_q * p * pow(p, -1, q)) % n
        return m
    
    def mod_inverse(self, a, m):
        # Extended Euclidean Algorithm to compute modular inverse
        #
        # Theory: Find x such that a × x ≡ 1 (mod m)
        # Returns: a⁻¹ mod m
        #
        # NOTE: This method is NOT USED in the current implementation!
        #   • Python 3.8+ has built-in support: pow(a, -1, m)
        #   • The code uses pow(q, -1, p) and pow(p, -1, q) directly in crt()
        #   • This method is kept for educational purposes or Python < 3.8
        #
        # How it works:
        #   Extended Euclidean Algorithm finds gcd(a, m) and the coefficients
        #   such that: a×x + m×y = gcd(a, m)
        #   When gcd(a, m) = 1, we have: a×x ≡ 1 (mod m)
        #   Therefore: x ≡ a⁻¹ (mod m)
        #
        # Example: Find 7⁻¹ mod 11
        #   7 × 8 = 56 = 5×11 + 1
        #   So: 7 × 8 ≡ 1 (mod 11)
        #   Therefore: 7⁻¹ ≡ 8 (mod 11)
        #
        # Time complexity: O(log min(a, m))
        
        m0, x0, x1 = m, 0, 1
        if m == 1:
            return 0
        while a > 1:
            q = a // m
            m, a = a % m, m
            x0, x1 = x1 - q * x0, x0
        if x1 < 0:
            x1 += m0
        return x1


if __name__ == "__main__":
    # ═══════════════════════════════════════════════════════════════════════════
    # RABIN CRYPTOSYSTEM - COMPLETE WORKFLOW
    # ═══════════════════════════════════════════════════════════════════════════
    #
    # SUMMARY OF THE PROCESS:
    #   1. Key Generation: Choose p, q where p ≡ q ≡ 3 (mod 4)
    #   2. Compute: n = p × q (PUBLIC KEY: n, PRIVATE KEY: p, q)
    #   3. Encryption: C = M² mod n (very fast, just one squaring)
    #   4. Decryption: Find M from C using p and q
    #      a. Compute r_p = C^((p+1)/4) mod p
    #      b. Compute r_q = C^((q+1)/4) mod q
    #      c. Use CRT with (±r_p, ±r_q) to get 4 candidates
    #      d. Return all 4 or identify correct plaintext using context
    #
    # SECURITY:
    #   • Breaking the system requires factoring n = p × q
    #   • Known to be equivalent to factoring: recovering M is as hard as factoring
    #   • Faster encryption than RSA (just one squaring vs. e-th power)
    #   • Slower decryption (must compute 4 square roots)
    #
    # GOTCHAS & DESIGN ISSUES:
    #
    #   ⚠️ AMBIGUITY PROBLEM:
    #      • Decryption returns 4 possible plaintexts
    #      • Without additional info, impossible to determine which is correct
    #      • Solutions: Use redundancy in plaintext or padding schemes
    #
    #   ⚠️ DETERMINISTIC ENCRYPTION:
    #      • Same plaintext always gives same ciphertext
    #      • Vulnerable to statistical attacks
    #      • Real systems use randomized padding (like OAEP)
    #
    #   ⚠️ CONSTRAINT REQUIREMENT:
    #      • MUST have p ≡ 3 (mod 4) and q ≡ 3 (mod 4)
    #      • Otherwise, computing square roots becomes hard
    #      • This is a significant restriction on prime choice
    #
    #   ⚠️ MALLEABLE CIPHERTEXT:
    #      • If C = M² is ciphertext for M, then C is also valid ciphertext for -M
    #      • And C is also valid for other square roots
    #      • Can be exploited in certain scenarios
    #
    # ADVANTAGES:
    #   ✓ Simpler encryption than RSA (quadratic vs. arbitrary exponent)
    #   ✓ Faster encryption
    #   ✓ Provably as secure as factoring
    #   ✓ More elegant mathematics
    #
    # DISADVANTAGES:
    #   ✗ Ambiguity in decryption (4 possible plaintexts)
    #   ✗ Restricted prime selection (p, q ≡ 3 mod 4)
    #   ✗ Deterministic (no randomness in encryption)
    #   ✗ Less widely adopted than RSA
    #
    # ═══════════════════════════════════════════════════════════════════════════
    
    # Example usage of Rabin Cryptosystem
    p = int(input("Enter prime p (where p ≡ 3 mod 4): "))
    q = int(input("Enter prime q (where q ≡ 3 mod 4): "))
    m = int(input("Enter message m to encrypt (m < n): "))
    
    # Initialize Rabin cryptosystem
    rabin = Rabin(p, q)
    n = rabin.n
    
    print(f"\n{'='*60}")
    print(f"Rabin Cryptosystem Demo")
    print(f"{'='*60}")
    print(f"Public Key: n = {n}")
    print(f"Private Key: (p = {p}, q = {q})")
    print(f"\n{'─'*60}")
    
    # ENCRYPTION PHASE
    ciphertext = rabin.encrypt(m)
    print(f"\n🔒 ENCRYPTION PHASE:")
    print(f"  Message: M = {m}")
    print(f"  Formula: C = M² mod n")
    print(f"  Computation: C = {m}² mod {n} = {ciphertext}")
    print(f"  Ciphertext: C = {ciphertext}")
    print(f"\n  Explanation:")
    print(f"    • This is the public operation")
    print(f"    • Only public key n is needed")
    print(f"    • Very fast: just one modular squaring")
    print(f"    • Secure because finding M from C requires factoring n")
    
    # DECRYPTION PHASE
    plaintexts = rabin.decrypt(ciphertext)
    print(f"\n{'─'*60}")
    print(f"\n🔓 DECRYPTION PHASE:")
    print(f"  Ciphertext: C = {ciphertext}")
    print(f"  Using private key (p = {p}, q = {q}), we compute:")
    print(f"\n  Step 1: Compute square roots modulo p")
    r_p = pow(ciphertext, (p + 1) // 4, p)
    print(f"    r_p = C^((p+1)/4) mod p = {ciphertext}^({(p+1)//4}) mod {p} = {r_p}")
    print(f"\n  Step 2: Compute square roots modulo q")
    r_q = pow(ciphertext, (q + 1) // 4, q)
    print(f"    r_q = C^((q+1)/4) mod q = {ciphertext}^({(q+1)//4}) mod {q} = {r_q}")
    print(f"\n  Step 3: Use Chinese Remainder Theorem (CRT) with:")
    print(f"    • (+r_p, +r_q) → M1")
    print(f"    • (+r_p, -r_q) → M2")
    print(f"    • (-r_p, +r_q) → M3")
    print(f"    • (-r_p, -r_q) → M4")
    print(f"\n  ⚠️ AMBIGUITY: Rabin decryption produces 4 possible plaintexts:")
    for i, pt in enumerate(plaintexts, 1):
        is_original = "← ORIGINAL" if pt == m else ""
        print(f"    M{i} = {pt} {is_original}")
    
    # VERIFICATION
    print(f"\n{'─'*60}")
    print(f"\n✅ VERIFICATION:")
    if m in plaintexts:
        print(f"  Original message {m} found in decrypted plaintexts!")
        print(f"  Decryption successful! (One of the 4 candidates is correct)")
    else:
        print(f"  ERROR: Original message {m} NOT found in plaintexts!")
    
    # Why did we get 4 solutions?
    print(f"\n{'─'*60}")
    print(f"\n📝 WHY 4 SOLUTIONS?")
    print(f"  • Since M² ≡ (-M)² (mod n), there are multiple square roots")
    print(f"  • More precisely:")
    print(f"    - Both +r_p and -r_p satisfy: (±r_p)² ≡ C (mod p)")
    print(f"    - Both +r_q and -r_q satisfy: (±r_q)² ≡ C (mod q)")
    print(f"    - By CRT: 2 choices for p × 2 choices for q = 4 candidates")
    print(f"\n  • This is the 'ambiguity problem' of Rabin cryptosystem")
    print(f"  • Real implementations use padding/redundancy to identify correct M")
    print(f"\n{'='*60}")

#     output:
# └─$ /usr/bin/python /home/dev/project/crypto/rabin.py
# Enter prime p (where p ≡ 3 mod 4): 7
# Enter prime q (where q ≡ 3 mod 4): 11
# Enter message m to encrypt (m < n): 20

# ============================================================
# Rabin Cryptosystem Demo
# ============================================================
# Public Key: n = 77
# Private Key: (p = 7, q = 11)

# ────────────────────────────────────────────────────────────

# 🔒 ENCRYPTION PHASE:
#   Message: M = 20
#   Formula: C = M² mod n
#   Computation: C = 20² mod 77 = 15
#   Ciphertext: C = 15

#   Explanation:
#     • This is the public operation
#     • Only public key n is needed
#     • Very fast: just one modular squaring
#     • Secure because finding M from C requires factoring n

# ────────────────────────────────────────────────────────────

# 🔓 DECRYPTION PHASE:
#   Ciphertext: C = 15
#   Using private key (p = 7, q = 11), we compute:

#   Step 1: Compute square roots modulo p
#     r_p = C^((p+1)/4) mod p = 15^(2) mod 7 = 1

#   Step 2: Compute square roots modulo q
#     r_q = C^((q+1)/4) mod q = 15^(3) mod 11 = 9

#   Step 3: Use Chinese Remainder Theorem (CRT) with:
#     • (+r_p, +r_q) → M1
#     • (+r_p, -r_q) → M2
#     • (-r_p, +r_q) → M3
#     • (-r_p, -r_q) → M4

#   ⚠️ AMBIGUITY: Rabin decryption produces 4 possible plaintexts:
#     M1 = 64 
#     M2 = 57 
#     M3 = 20 ← ORIGINAL
#     M4 = 13 

# ────────────────────────────────────────────────────────────

# ✅ VERIFICATION:
#   Original message 20 found in decrypted plaintexts!
#   Decryption successful! (One of the 4 candidates is correct)

# ────────────────────────────────────────────────────────────

# 📝 WHY 4 SOLUTIONS?
#   • Since M² ≡ (-M)² (mod n), there are multiple square roots
#   • More precisely:
#     - Both +r_p and -r_p satisfy: (±r_p)² ≡ C (mod p)
#     - Both +r_q and -r_q satisfy: (±r_q)² ≡ C (mod q)
#     - By CRT: 2 choices for p × 2 choices for q = 4 candidates

#   • This is the 'ambiguity problem' of Rabin cryptosystem
#   • Real implementations use padding/redundancy to identify correct M

# ============================================================
                                                              

