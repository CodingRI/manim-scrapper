from Crypto.Cipher import DES
from Crypto.Util.Padding import pad, unpad
import base64

# Function to encrypt
def des_encrypt(plaintext, key):
    key = key.encode('utf-8')[:8]  # DES key must be 8 bytes
    cipher = DES.new(key, DES.MODE_ECB)

    padded_text = pad(plaintext.encode(), DES.block_size)
    encrypted = cipher.encrypt(padded_text)

    return base64.b64encode(encrypted).decode()


# Function to decrypt
def des_decrypt(ciphertext, key):
    key = key.encode('utf-8')[:8]
    cipher = DES.new(key, DES.MODE_ECB)

    decoded = base64.b64decode(ciphertext)
    decrypted = cipher.decrypt(decoded)

    return unpad(decrypted, DES.block_size).decode()


# Main Program
if __name__ == "__main__":
    message = input("Enter message: ")
    key = input("Enter key (min 8 characters): ")

    encrypted_text = des_encrypt(message, key)
    print("\nEncrypted Text:", encrypted_text)

    decrypted_text = des_decrypt(encrypted_text, key)
    print("Decrypted Text:", decrypted_text)
