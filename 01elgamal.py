# ----------- ElGamal Encryption / Decryption -----------
class ElGamalCrypto:

    def public_key(self, alpha, a, p):
        # Theory: β = α^a mod p
        # Generates public key β from private key a, primitive root α, and prime p
        return pow(alpha, a, p)

    def encrypt(self, alpha, beta, m, k, p):
        # Theory: y1 = α^k mod p, y2 = (β^k * m) mod p
        # Ciphertext (y1, y2) encrypts message m using public key β and random k
        y1 = pow(alpha, k, p)
        y2 = (pow(beta, k, p) * m) % p
        print("Ciphertext:", (y1, y2))
        return y1, y2

    def decrypt(self, y1, y2, a, p):
        # Theory: s = y1^a mod p, m = (y2 * s^(-1)) mod p
        # Recovers plaintext m from ciphertext (y1, y2) using private key a
        s = pow(y1, a, p)
        s_inv = pow(s, -1, p)
        m = (y2 * s_inv) % p
        print("Decrypted message:", m)
        return m
# ----------- ElGamal Signature / Verification -----------
class ElGamalSignature:

    def sign(self, m, a, k, p, alpha):
        # Theory: r = α^k mod p, s = k^(-1)(m - ar) mod (p-1)
        # Signature (r, s) signs message m using private key a and random k
        r = pow(alpha, k, p)
        k_inv = pow(k, -1, p - 1)
        s = (k_inv * (m - a * r)) % (p - 1)
        print("Signature:", (r, s))
        return r, s

    def verify(self, m, r, s, beta, alpha, p):
        # Theory: v1 = α^m mod p, v2 = (β^r * r^s) mod p
        # Signature is valid if v1 ≡ v2 (mod p)
        v1 = pow(alpha, m, p)
        v2 = (pow(beta, r, p) * pow(r, s, p)) % p

        print("Verification:", "Valid" if v1 == v2 else "Invalid")
        return v1 == v2


# ----------- MAIN DRIVER -----------
if __name__ == "__main__":

    p = int(input("Enter a prime number: "))
    alpha = int(input("Enter a primitive root modulo p: "))
    a = int(input("Enter private key (a < p): "))
    m = int(input("Enter message (m < p): "))
    k = int(input("Enter random k (k < p-1): "))

    crypto = ElGamalCrypto()
    signature = ElGamalSignature()

    # Public key
    beta = crypto.public_key(alpha, a, p)
    print("Public key:", (alpha, beta))

    # Encryption / Decryption (same inputs)
    y1, y2 = crypto.encrypt(alpha, beta, m, k, p)
    crypto.decrypt(y1, y2, a, p)

    # Signature / Verification (same inputs)
    r, s = signature.sign(m, a, k, p, alpha)
    signature.verify(m, r, s, beta, alpha, p)