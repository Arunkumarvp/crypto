# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                                                                            ║
# ║         MERKLE-HELLMAN KNAPSACK CRYPTOSYSTEM - EXAM REVISION               ║
# ║                  (Easy-to-Understand Study Version)                        ║
# ║                                                                            ║
# ╚════════════════════════════════════════════════════════════════════════════╝
#
# ═══════════════════════════════════════════════════════════════════════════════
# 🎯 QUICK SUMMARY - LEARN THIS FIRST!
# ═══════════════════════════════════════════════════════════════════════════════
#
# What is the Knapsack Problem?
# ────────────────────────────
# Imagine you have a backpack (knapsack) and several items with different weights.
# You want to fit items such that the total weight equals exactly some target value.
# Question: Which items do you select?
#
# This is HARD to solve in general (NP-complete).
# BUT if the weights are "superincreasing", it's EASY.
#
# ═══════════════════════════════════════════════════════════════════════════════
# 📚 KEY CONCEPTS TO UNDERSTAND
# ═══════════════════════════════════════════════════════════════════════════════
#
# 1️⃣ SUPERINCREASING SEQUENCE
#    ─────────────────────────
#    A sequence where EACH element is LARGER than the sum of ALL previous elements.
#
#    Example:  [1, 2, 5, 10, 20]
#             1        (first)
#             2 > 1    ✓
#             5 > (1+2=3)    ✓
#             10 > (1+2+5=8)    ✓
#             20 > (1+2+5+10=18)    ✓
#
#    WHY IT'S EASY TO SOLVE:
#    • Start from the LARGEST element
#    • If element ≤ target, include it (greedily!)
#    • Move to next smaller element
#    • Repeat until done
#
#    GREEDY EXAMPLE: Target = 23, Sequence = [1, 2, 5, 10, 20]
#    • Is 20 ≤ 23? YES → Take 20, remaining = 3
#    • Is 10 ≤ 3?  NO  → Skip 10
#    • Is 5 ≤ 3?   NO  → Skip 5
#    • Is 2 ≤ 3?   YES → Take 2, remaining = 1
#    • Is 1 ≤ 1?   YES → Take 1, remaining = 0
#    → Solution: [1, 0, 0, 1, 1] (indices where we took items)
#
#
# 2️⃣ THE TRANSFORMATION (Hiding the Secret)
#    ──────────────────────────────────────
#    To hide the superincreasing property:
#
#    PUBLIC KEY = (Private sequence × Random multiplier) mod (Random modulus)
#
#    b_i = (m × a_i) mod w
#
#    Where:
#    • a = superincreasing sequence (PRIVATE - the trapdoor)
#    • m = random multiplier
#    • w = random modulus (larger than sum of all a_i)
#    • b = public key (looks random, but hides secret structure)
#
#    Example: a = [1, 2, 5, 10]
#             m = 17, w = 100
#             b = [(17×1) mod 100, (17×2) mod 100, (17×5) mod 100, (17×10) mod 100]
#               = [17, 34, 85, 70]
#
#    NOW the public key [17, 34, 85, 70] looks random!
#    But if you know m and w, you can recover [1, 2, 5, 10]
#
#
# 3️⃣ ENCRYPTION (Easy for everyone - using public key)
#    ────────────────────────────────────────────────
#    Message = binary string (e.g., "1011")
#    Ciphertext = SUM of (public_key[i] × message[i])
#
#    Example:
#    Message = "1011"
#    Public key = [17, 34, 85, 70]
#    C = 17×1 + 34×0 + 85×1 + 70×1 = 17 + 0 + 85 + 70 = 172
#
#
# 4️⃣ DECRYPTION (Hard without private key, easy with it)
#    ───────────────────────────────────────────────────
#    Step 1: Transform ciphertext using private key
#            C' = (m_inverse × Ciphertext) mod w
#    
#    Step 2: Solve the superincreasing knapsack greedily!
#            (This is now easy because a is superincreasing)
#
#    Example:
#    Ciphertext = 172
#    Private key: a = [1, 2, 5, 10], m = 17, w = 100
#    
#    Find m_inverse: (17 × m_inverse) ≡ 1 (mod 100)
#                    Answer: m_inverse = 53
#    
#    C' = (53 × 172) mod 100 = 9116 mod 100 = 16
#    
#    Now solve: Which elements from [1, 2, 5, 10] sum to 16?
#    • Is 10 ≤ 16? YES → Take 10, remaining = 6
#    • Is 5 ≤ 6?   YES → Take 5, remaining = 1
#    • Is 2 ≤ 1?   NO  → Skip
#    • Is 1 ≤ 1?   YES → Take 1, remaining = 0
#    → Message: [0, 1, 1, 1] = "0111" (indices that match)
#
#
# ═══════════════════════════════════════════════════════════════════════════════
# 🔍 EXAM IMPORTANT POINTS
# ═══════════════════════════════════════════════════════════════════════════════
#
# ✓ Encryption: C = Σ(b_i × m_i) where m_i ∈ {0,1} and b is public key
# ✓ Private key has TWO roles:
#   1. Contains superincreasing sequence a (makes knapsack solvable)
#   2. Stores m and w (transforms it back from public key)
# ✓ Security: Based on subset-sum being NP-complete
# ✓ Greedy algorithm works ONLY for superincreasing sequences
# ✗ BROKEN: Lattice reduction attacks (Shamir 1984)
#
# ═══════════════════════════════════════════════════════════════════════════════


import random


class MerkleHellmanKnapsack:
    """
    Merkle-Hellman Knapsack Cryptosystem
    
    How it works in 4 steps:
    1. KEY GENERATION: Create superincreasing sequence, transform it
    2. ENCRYPTION: Message bits × public key = ciphertext
    3. DECRYPTION: Undo transformation, solve easy superincreasing problem
    4. VERIFICATION: Check message is recovered correctly
    """
    
    def __init__(self, n):
        # 📍 SETUP: How many bits will our message be?
        # n = number of bits in plaintext
        self.n = n
        self.private_key = None
        self.public_key = None
    
    def generate_superincreasing_sequence(self):
        """
        STEP 1: Generate the SECRET superincreasing sequence
        
        This is the PRIVATE TRAPDOOR - only we know this!
        
        Algorithm:
        • Start with small random number
        • Each next number > sum of all previous
        • Repeat n times
        """
        sequence = []
        current_sum = 0
        value = random.randint(1, 10)
        
        for i in range(self.n):
            sequence.append(value)
            current_sum += value
            # Next value MUST be bigger than current sum
            value = random.randint(current_sum + 1, current_sum + 100)
        
        return sequence
    
    def generate_keys(self):
        """
        STEP 2: Create PUBLIC and PRIVATE keys
        
        PRIVATE KEY: (a, m, w) - Keep secret!
          a = superincreasing sequence [a₁, a₂, ..., aₙ]
          m = random multiplier
          w = random modulus
        
        PUBLIC KEY: b where b_i = (m × a_i) mod w
          Looks random! No one can tell it's built from a
        
        Math: PUBLIC_KEY is scrambled version of PRIVATE_KEY
        """
        # Generate the secret superincreasing sequence
        a = self.generate_superincreasing_sequence()
        
        # Choose w = random number larger than sum(a)
        w_min = sum(a) + 1
        w = random.randint(w_min, w_min + 10000)
        
        # Choose m = random multiplier that's coprime with w
        m = random.randint(2, w - 1)
        while self.gcd(m, w) != 1:
            m = random.randint(2, w - 1)
        
        # Transform: PUBLIC_KEY = (m × SECRET) mod w
        b = [(m * ai) % w for ai in a]
        
        # Store keys
        self.private_key = {'a': a, 'm': m, 'w': w}
        self.public_key = b
        
        return b, (a, m, w)
    
    def gcd(self, a, b):
        """Greatest Common Divisor - check if m and w can be coprime"""
        while b:
            a, b = b, a % b
        return a
    
    def encrypt(self, message_bits):
        """
        STEP 3: ENCRYPTION (anyone can do this with public key)
        
        Input: Message as binary string (e.g., "1011")
        Output: Single number (ciphertext)
        
        Formula: C = Σ(b_i × message_i)
        
        This is just a weighted sum!
        For each position where message has a '1', add the corresponding
        element from the public key.
        
        Example:
          Message:   1 0 1 1
          Pub key: [17, 34, 85, 70]
          C = 17×1 + 34×0 + 85×1 + 70×1 = 172
        """
        if not self.public_key:
            raise ValueError("❌ No keys generated! Call generate_keys() first.")
        
        if len(message_bits) != self.n:
            raise ValueError(f"❌ Message must be exactly {self.n} bits")
        
        # Convert string to list of integers
        if isinstance(message_bits, str):
            bits = [int(b) for b in message_bits]
        else:
            bits = message_bits
        
        # Compute: ciphertext = sum of public_key[i] where message[i] = 1
        ciphertext = sum(self.public_key[i] * bits[i] for i in range(self.n))
        
        return ciphertext
    
    def decrypt(self, ciphertext):
        """
        STEP 4: DECRYPTION (only we can do this - we have the private key!)
        
        Two-step process:
        
        STEP 4a: Transform ciphertext back
                 C' = (m_inverse × C) mod w
                 This "undoes" the transformation
        
        STEP 4b: Solve the superincreasing knapsack GREEDILY
                 Start from largest element, work downward
                 Use greedy algorithm
        
        Why this works:
        • Original: C = Σ((m × a_i) mod w) × message_i)
        • After transform: C' ≈ Σ(a_i × message_i)
        • Since a is superincreasing, greedy works!
        """
        if not self.private_key:
            raise ValueError("❌ No private key! Cannot decrypt.")
        
        a = self.private_key['a']
        m = self.private_key['m']
        w = self.private_key['w']
        
        # STEP 4a: Undo the transformation
        m_inv = self.mod_inverse(m, w)
        c_prime = (m_inv * ciphertext) % w
        
        # STEP 4b: Greedy algorithm for superincreasing knapsack
        # Algorithm:
        #   1. Start with largest element
        #   2. If element ≤ remaining sum, include it (bit = 1)
        #   3. Otherwise, skip it (bit = 0)
        #   4. Move to next smaller element
        #   5. Repeat
        
        message_bits = [0] * self.n
        remaining = c_prime
        
        for i in range(self.n - 1, -1, -1):  # Start from largest
            if remaining >= a[i]:
                message_bits[i] = 1
                remaining -= a[i]
        
        return ''.join(map(str, message_bits))
    
    def mod_inverse(self, a, m):
        """
        Find m_inverse such that (a × m_inverse) ≡ 1 (mod m)
        
        We need this to undo the transformation during decryption
        """
        try:
            return pow(a, -1, m)  # Python 3.8+ built-in
        except ValueError:
            raise ValueError(f"❌ Modular inverse doesn't exist for {a} mod {m}")


# ═══════════════════════════════════════════════════════════════════════════════
# 📖 EXAM STUDY SESSION
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("\n" + "╔" + "═" * 78 + "╗")
    print("║" + " MERKLE-HELLMAN KNAPSACK - EXAM STUDY VERSION".center(78) + "║")
    print("╚" + "═" * 78 + "╝")
    
    n_bits = int(input("\n📍 Enter number of bits (n): "))
    
    # ─────────────────────────────────────────────────────────────────────────────
    # PHASE 1: KEY GENERATION
    # ─────────────────────────────────────────────────────────────────────────────
    print("\n" + "─" * 78)
    print("PHASE 1: 🔑 KEY GENERATION (This happens once, at setup)")
    print("─" * 78)
    
    knapsack = MerkleHellmanKnapsack(n_bits)
    public_key, (a, m, w) = knapsack.generate_keys()
    
    print(f"\n✓ PRIVATE KEY (Secret - only owner has this!):")
    print(f"  ├─ Superincreasing sequence a: {a}")
    print(f"  ├─ Multiplier m: {m}")
    print(f"  └─ Modulus w: {w}")
    print(f"\n  Why this is secret:")
    print(f"    • 'a' is superincreasing (knows about this = can solve easily)")
    print(f"    • 'm' and 'w' are the transformation keys")
    print(f"    • Together: (a, m, w) = the trapdoor for decryption")
    
    print(f"\n✓ PUBLIC KEY (Everyone can see this):")
    print(f"  b = {public_key}")
    print(f"\n  Why we can publish this:")
    print(f"    • Computed as: b_i = (m × a_i) mod w")
    print(f"    • Looks random - no one can tell it's from 'a'")
    print(f"    • Computing b from public key alone is HARD")
    print(f"    • Need private key (a, m, w) to invert it")
    
    # ─────────────────────────────────────────────────────────────────────────────
    # PHASE 2: ENCRYPTION
    # ─────────────────────────────────────────────────────────────────────────────
    print("\n" + "─" * 78)
    print("PHASE 2: 🔒 ENCRYPTION (Sender encrypts using public key)")
    print("─" * 78)
    
    message = input(f"\n📝 Enter binary message ({n_bits} bits): ").strip()
    
    if len(message) != n_bits:
        print(f"❌ Error: Message must be exactly {n_bits} bits")
    else:
        print(f"\n✓ Message received: {message}")
        print(f"\n  Message breakdown:")
        for i, bit in enumerate(message):
            if bit == '1':
                print(f"    Position {i}: BIT=1 → Include b[{i}]={public_key[i]}")
            else:
                print(f"    Position {i}: BIT=0 → Skip b[{i}]={public_key[i]}")
        
        # Encrypt
        ciphertext = knapsack.encrypt(message)
        
        # Show calculation
        terms = [f"{public_key[i]}" for i in range(n_bits) if message[i] == '1']
        calculation = " + ".join(terms) if terms else "0"
        
        print(f"\n  Formula: C = Σ(b_i × message_i)")
        print(f"  C = {calculation}")
        print(f"  C = {ciphertext}")
        
        print(f"\n✓ CIPHERTEXT: {ciphertext}")
        print(f"\n  This ciphertext is sent to the receiver")
        print(f"  Anyone can compute it (public key is public)")
        print(f"  But no one can decrypt it (need private key!)")
        
        # ─────────────────────────────────────────────────────────────────────────────
        # PHASE 3: DECRYPTION
        # ─────────────────────────────────────────────────────────────────────────────
        print("\n" + "─" * 78)
        print("PHASE 3: 🔓 DECRYPTION (Receiver decrypts using private key)")
        print("─" * 78)
        
        print(f"\n✓ CIPHERTEXT received: {ciphertext}")
        print(f"\n  Only the owner of the private key can decrypt!")
        print(f"  We have: a={a}, m={m}, w={w}")
        
        # Step 1: Compute modular inverse
        m_inv = knapsack.mod_inverse(m, w)
        print(f"\n  STEP 1: Compute m_inverse")
        print(f"    Find x such that: (m × x) ≡ 1 (mod w)")
        print(f"    i.e., ({m} × x) ≡ 1 (mod {w})")
        print(f"    Answer: m_inverse = {m_inv}")
        print(f"    Verify: ({m} × {m_inv}) mod {w} = {(m * m_inv) % w} ✓")
        
        # Step 2: Transform ciphertext
        c_prime = (m_inv * ciphertext) % w
        print(f"\n  STEP 2: Transform ciphertext")
        print(f"    C' = (m_inverse × C) mod w")
        print(f"    C' = ({m_inv} × {ciphertext}) mod {w}")
        print(f"    C' = {c_prime}")
        
        # Step 3: Solve superincreasing knapsack
        print(f"\n  STEP 3: Solve superincreasing knapsack (GREEDY ALGORITHM)")
        print(f"    Sequence a = {a}")
        print(f"    Target = {c_prime}")
        print(f"\n    Algorithm: Start from LARGEST, move to SMALLEST")
        
        recovered_bits = [0] * n_bits
        remaining = c_prime
        
        print(f"    Starting with remaining = {remaining}")
        for i in range(n_bits - 1, -1, -1):
            if remaining >= a[i]:
                recovered_bits[i] = 1
                old_remaining = remaining
                remaining -= a[i]
                print(f"      a[{i}]={a[i]:3} ≤ {old_remaining:3}? YES → Take it, remaining = {remaining}")
            else:
                print(f"      a[{i}]={a[i]:3} ≤ {remaining:3}? NO  → Skip it")
        
        recovered_message = ''.join(map(str, recovered_bits))
        
        print(f"\n  RECOVERED MESSAGE: {recovered_message}")
        
        # ─────────────────────────────────────────────────────────────────────────────
        # PHASE 4: VERIFICATION
        # ─────────────────────────────────────────────────────────────────────────────
        print("\n" + "─" * 78)
        print("PHASE 4: ✅ VERIFICATION")
        print("─" * 78)
        
        print(f"\n  Original message:   {message}")
        print(f"  Recovered message:  {recovered_message}")
        
        if message == recovered_message:
            print(f"\n  ✅ SUCCESS! Message decrypted correctly!")
            print(f"     The cryptosystem works!")
        else:
            print(f"\n  ❌ FAILURE! Messages don't match")
            print(f"     Something went wrong")
        
        # ─────────────────────────────────────────────────────────────────────────────
        # SUMMARY
        # ─────────────────────────────────────────────────────────────────────────────
        print("\n" + "═" * 78)
        print("📚 KEY EXAM POINTS TO REMEMBER")
        print("═" * 78)
        print("""
  1️⃣ SUPERINCREASING SEQUENCE
     └─ Each element > sum of all previous
     └─ Greedy algorithm solves it easily
  
  2️⃣ PUBLIC KEY
     └─ Transformation: b_i = (m × a_i) mod w
     └─ Hides the superincreasing property
     └─ Anyone can use for encryption
  
  3️⃣ ENCRYPTION
     └─ C = Σ(b_i × message_i) where message_i ∈ {0,1}
     └─ Simple weighted sum
     └─ Public operation
  
  4️⃣ DECRYPTION
     └─ Transform: C' = (m_inverse × C) mod w
     └─ Solve superincreasing knapsack (greedy)
     └─ Only possible with private key
  
  5️⃣ SECURITY
     └─ Based on: Subset sum is NP-complete
     └─ Encryption alone is hard
     └─ Decryption hard without (a, m, w)
  
  6️⃣ WHY GREEDY WORKS
     └─ Works ONLY for superincreasing sequences
     └─ Regular knapsack: greedy fails (use DP)
     └─ That's the whole trick!
  
  ⚠️  KNOWN BROKEN (Exam: mention this!)
      └─ Shamir's lattice reduction attack (1984)
      └─ BUT understand WHY the basic scheme works
      └─ That's what exams test
        """)
        print("═" * 78 + "\n")
