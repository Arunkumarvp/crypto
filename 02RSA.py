#------------------RSA Cryptosystem------------------#

# 🔐 RSA – BASIC IDEA
# RSA is a public-key cryptosystem based on the difficulty of factorizing large numbers.
# Security relies on: Hard problem of factoring n = p × q
#
# Uses:
#   • Public Key (e, n) → for encryption / verification
#   • Private Key (d, n) → for decryption / signing

# ⚙️ KEY GENERATION (Core Theory)
# 1. Choose two large primes: p, q
# 2. Compute: n = p × q
# 3. Compute Euler's Totient: φ(n) = (p-1)(q-1)
# 4. Choose public exponent: e such that gcd(e, φ(n)) = 1
# 5. Compute private key: d ≡ e^(-1) mod φ(n)
#
# Result:
#   • Public Key = (e, n)
#   • Private Key = (d, n)

class RSA:
    def __init__(self, p, q):
        # Theory: Initialize RSA with two primes p and q
        # Compute n = p × q
        # Compute φ(n) = (p-1)(q-1) - Euler's Totient Function
        self.p = p
        self.q = q
        self.n = p * q
        self.phi = (p - 1) * (q - 1)

    def public_key(self, e):
        # Theory: e is the public exponent
        # Requirement: gcd(e, φ(n)) = 1 (e and φ(n) must be coprime)
        # Returns e as the public exponent
        if self.gcd(e, self.phi) != 1:
            raise ValueError("e must be coprime to phi(n)")
        return e

    def private_key(self, e):
        # Theory: d ≡ e^(-1) mod φ(n)
        # d is the modular multiplicative inverse of e modulo φ(n)
        # Property: (e × d) mod φ(n) = 1
        d = self.mod_inverse(e, self.phi)
        return d

    def encrypt(self, m, e):
        # 🔒 ENCRYPTION: C = M^e mod n
        # Takes plaintext message M and public exponent e
        # Returns ciphertext C using receiver's public key (e, n)
        return pow(m, e, self.n)

    def decrypt(self, c, d):
        # 🔓 DECRYPTION: M = C^d mod n
        # Takes ciphertext C and private exponent d
        # Returns plaintext message M using private key (d, n)
        # Works because of modular arithmetic properties: (M^e)^d ≡ M (mod n)
        return pow(c, d, self.n)

    def gcd(self, a, b):
        while b:
            a, b = b, a % b
        return a

    def mod_inverse(self, a, m):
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

    def verification(self, m, c, e):
        # ✔️ SIGNATURE VERIFICATION: M = S^e mod n
        # Theory: Recover message by raising signature S to public exponent e
        # If recovered message matches original → ✔ Valid signature
        # Uses public key to verify (reverse of signing)
        # In RSA Digital Signature, verification checks if S^e mod n == M
        # where S is the signature and M is the original message
        decoded_m = pow(c, e, self.n)
        is_valid = decoded_m == m
        print(f"Verification: {'Valid' if is_valid else 'Invalid'} (Decoded: {decoded_m})")
        return is_valid
    
    def sign(self, m, d):
        # ✍️ DIGITAL SIGNATURE: S = M^d mod n
        # Sign message M using private exponent d
        # Theory: S = M^d mod n
        # Only owner of private key can generate this signature
        # Uses private key instead of public key (reverse of encryption)
        signature = pow(m, d, self.n)
        print(f"Signature: {signature}")
        return signature


if __name__ == "__main__":
    # Example usage
    p = int(input("Enter prime p: "))
    q = int(input("Enter prime q: "))
    e = int(input("Enter public exponent e: "))
    m = int(input("Enter message m: "))

    rsa = RSA(p, q)
    
    # Keys
    d = rsa.private_key(e)
    print(f"Public Key: (e={e}, n={rsa.n})")
    print(f"Private Key: (d={d}, n={rsa.n})")

    # Encryption / Decryption
    ciphertext = rsa.encrypt(m, e)
    print(f"Ciphertext: {ciphertext}")
    decrypted = rsa.decrypt(ciphertext, d)
    print(f"Decrypted Message: {decrypted}")

    # Signature Verification (using d to sign, e to verify)
    signature = rsa.decrypt(m, d) # Signing is m^d mod n
    rsa.verification(m, signature, e)

#output : 
#└─$ /usr/bin/python /home/dev/project/crypto/02RSA.py
# Enter prime p: 3
# Enter prime q: 11
# Enter public exponent e: 3
# Enter message m: 4
# Public Key: (e=3, n=33)
# Private Key: (d=7, n=33)
# Ciphertext: 31
# Decrypted Message: 4
# Verification: Valid (Decoded: 4)