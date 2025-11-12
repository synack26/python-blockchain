# STEP 4: PROOF OF WORK (PoW)
# Materi: Konsep mining dengan difficulty

import time
import hashlib

class Block:
    def __init__(self, index, previous_hash, data):
        self.index = index
        self.previous_hash = previous_hash
        self.data = data
        self.timestamp = time.time()
        self.nonce = 0
        self.hash = self.calculate_hash()
    
    def calculate_hash(self):
        block_string = f"{self.index}{self.previous_hash}{self.data}{self.timestamp}{self.nonce}"
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def proof_of_work(self, difficulty):
        target = "0" * difficulty
        print(f"Mining Block #{self.index}...", end="")
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
            # Update di baris yang sama dengan \r
            print(f"\rMining Block #{self.index}... Nonce: {self.nonce:,} | Hash: {self.hash[:32]}...", end="", flush=True)
        print(f"\r✓ Block #{self.index} mined! Nonce: {self.nonce:,} | Hash: {self.hash[:32]}...")

    def __str__(self):
        return f"Block #{self.index} | Hash: {self.hash[:16]}... | Nonce: {self.nonce} | Data: {self.data}"


class Blockchain:
    def __init__(self, difficulty=4):
        self.chain = []
        self.difficulty = difficulty
        self.create_genesis_block()
    
    def create_genesis_block(self):
        genesis_block = Block(0, "0", "Genesis Block")
        genesis_block.proof_of_work(self.difficulty)
        self.chain.append(genesis_block)
    
    def add_block(self, data):
        previous_block = self.chain[-1]
        new_block = Block(
            index=len(self.chain),
            previous_hash=previous_block.hash,
            data=data
        )
        new_block.proof_of_work(self.difficulty)
        self.chain.append(new_block)
    
    def print_chain(self):
        for block in self.chain:
            print(block)


if __name__ == "__main__":
    print("=== BLOCKCHAIN DENGAN PROOF OF WORK ===")
    print("Difficulty: 2 (hash harus diawali 00)\n")
    
    blockchain = Blockchain(difficulty=4)
    
    blockchain.add_block("Transaksi: Ali -> Budi: 10 BTC")
    blockchain.add_block("Transaksi: Budi -> Citra: 5 BTC")
    
    print("\n=== HASIL BLOCKCHAIN ===")
    blockchain.print_chain()
    
    print("\n=== COBA DIFFICULTY LEBIH TINGGI ===")
    print("Difficulty: 6 (hash harus diawali 000000)\n")
    hard_blockchain = Blockchain(difficulty=5)
    hard_blockchain.add_block("Transaksi: Test")
