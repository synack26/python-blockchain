# STEP 5: MINING
# Materi: Proses mining dengan visualisasi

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
    
    def mine_block(self, difficulty):
        target = "0" * difficulty
        print(f"\nMining Block #{self.index}...")
        print(f"Target: Hash harus diawali dengan {target}")
        
        start_time = time.time()
        
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
            
            # Real-time update di satu baris
            print(f"\rTrying nonce {self.nonce:,}... | Hash: {self.hash[:32]}...", end="", flush=True)
        
        end_time = time.time()
        mining_time = end_time - start_time
        
        print(f"\r✓ Block #{self.index} MINED! " + " "*50)
        print(f"  Nonce: {self.nonce:,}")
        print(f"  Hash: {self.hash}")
        print(f"  Time: {mining_time:.2f} seconds")

    def __str__(self):
        return f"Block #{self.index} | Hash: {self.hash[:16]}... | Nonce: {self.nonce}"


class Blockchain:
    def __init__(self, difficulty=4):
        self.chain = []
        self.difficulty = difficulty
        self.create_genesis_block()
    
    def create_genesis_block(self):
        genesis_block = Block(0, "0", "Genesis Block")
        genesis_block.mine_block(self.difficulty)
        self.chain.append(genesis_block)
    
    def mine_new_block(self, data):
        previous_block = self.chain[-1]
        new_block = Block(
            index=len(self.chain),
            previous_hash=previous_block.hash,
            data=data
        )
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        return new_block
    
    def print_chain(self):
        print("\n" + "="*50)
        print("BLOCKCHAIN")
        print("="*50)
        for block in self.chain:
            print(block)
        print("="*50)


if __name__ == "__main__":
    print("="*50)
    print("SIMULASI MINING BLOCKCHAIN")
    print("="*50)
    
    blockchain = Blockchain(difficulty=4)
    
    blockchain.mine_new_block("Transaksi: Ali -> Budi: 10 BTC")
    blockchain.mine_new_block("Transaksi: Budi -> Citra: 5 BTC")
    
    blockchain.print_chain()
    
    print("\n💡 Semakin tinggi difficulty, semakin lama mining!")
