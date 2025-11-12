# STEP 1: BLOCK
# Materi: Konsep dasar Block

import time

class Block:
    def __init__(self, index, previous_hash, data):
        self.index = index
        self.previous_hash = previous_hash
        self.data = data
        self.timestamp = time.time()
        self.nonce = 0
        self.hash = ""

    def __str__(self):
        return f"Block #{self.index}\n" \
               f"Hash: {self.hash}\n" \
               f"Previous Hash: {self.previous_hash}\n" \
               f"Data: {self.data}\n" \
               f"Timestamp: {self.timestamp}\n" \
               f"Nonce: {self.nonce}\n"


if __name__ == "__main__":
    # Membuat block pertama (Genesis Block)
    block = Block(0, "0", "Genesis Block")
    print(block)
    
    # Membuat block kedua
    block2 = Block(1, "hash_block_sebelumnya", "Data transaksi 1")
    print(block2)
