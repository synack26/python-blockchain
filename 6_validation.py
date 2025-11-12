# STEP 6: VALIDASI CHAIN
# Materi: Validasi integritas blockchain (FINAL VERSION)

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
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
            # Real-time update
            print(f"\rMining Block #{self.index}... Nonce: {self.nonce:,} | Hash: {self.hash[:32]}...", end="", flush=True)
        print(f"\r✓ Block #{self.index} mined! Nonce: {self.nonce:,} | Hash: {self.hash[:32]}..." + " "*20)

    def __str__(self):
        return f"Block #{self.index}\n" \
               f"  Hash: {self.hash}\n" \
               f"  Previous Hash: {self.previous_hash}\n" \
               f"  Data: {self.data}\n" \
               f"  Nonce: {self.nonce}\n" \
               f"  Timestamp: {self.timestamp}"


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
    
    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            print(f"\nValidating Block #{i}...")
            print(f"  Current Hash: {current_block.hash}")
            print(f"  Calculated Hash: {current_block.calculate_hash()}")
            print(f"  Previous Hash: {current_block.previous_hash}")
            print(f"  Expected Previous Hash: {previous_block.hash}")
            print(f"  Difficulty Target: {'0' * self.difficulty}...\n")
            print("  Checking conditions...")
            
            # Validasi 1: Hash block sekarang benar
            if current_block.hash != current_block.calculate_hash():
                print(f"❌ Block #{i} hash tidak valid!")
                return False
            print("  ✓ Hash valid")
            
            # Validasi 2: Previous hash sesuai
            if current_block.previous_hash != previous_block.hash:
                print(f"❌ Block #{i} previous_hash tidak sesuai!")
                return False
            print("  ✓ Previous hash sesuai")
            
            # Validasi 3: Proof of Work terpenuhi
            if not current_block.hash.startswith("0" * self.difficulty):
                print(f"❌ Block #{i} tidak memenuhi Proof of Work!")
                return False
            print("  ✓ Proof of Work terpenuhi")
        
        return True
    
    def print_chain(self):
        print("\n" + "="*60)
        print("BLOCKCHAIN")
        print("="*60)
        for block in self.chain:
            print(block)
            print("-"*60)


if __name__ == "__main__":
    print("="*60)
    print("BLOCKCHAIN DENGAN VALIDASI")
    print("="*60)
    
    # Membuat blockchain
    blockchain = Blockchain(difficulty=4)
    print("\n✓ Genesis block created")
    
    # Menambah blocks
    print("\nMining new blocks...")
    blockchain.mine_new_block("Transaksi: Ali -> Budi: 10 BTC")
    print("✓ Block 1 mined")
    
    blockchain.mine_new_block("Transaksi: Budi -> Citra: 5 BTC")
    print("✓ Block 2 mined")
    
    blockchain.mine_new_block("Transaksi: Citra -> Doni: 3 BTC")
    print("✓ Block 3 mined")
    
    # Tampilkan blockchain
    blockchain.print_chain()
    
    # Validasi blockchain
    print("\n" + "="*60)
    print("VALIDASI BLOCKCHAIN")
    print("="*60)
    
    if blockchain.is_chain_valid():
        print("\n✅ Blockchain VALID!")
    else:
        print("\n❌ Blockchain TIDAK VALID!")
    
    # Simulasi serangan: ubah data
    print("\n" + "="*60)
    print("SIMULASI SERANGAN: Mengubah data Block #2")
    print("="*60)
    
    print(f"\nData asli: {blockchain.chain[2].data}")
    blockchain.chain[2].data = "Transaksi: Budi -> Hacker: 100 BTC"
    print(f"Data diubah: {blockchain.chain[2].data}")
    
    print("\nValidasi setelah perubahan:")
    if blockchain.is_chain_valid():
        print("✅ Blockchain VALID!")
    else:
        print("❌ Blockchain TIDAK VALID! (Terdeteksi manipulasi)")
    
    print("\n💡 Blockchain immutable: Setiap perubahan akan terdeteksi!")
