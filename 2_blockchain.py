# STEP 2: BLOCKCHAIN
# Materi: Menghubungkan Block menjadi Chain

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
        return f"Block #{self.index} | Hash: {self.hash[:10]}... | Data: {self.data}"


class Blockchain:
    def __init__(self):
        self.chain = []
        self.create_genesis_block()
    
    def create_genesis_block(self):
        genesis_block = Block(0, "0", "Genesis Block")
        self.chain.append(genesis_block)
    
    def add_block(self, data):
        previous_block = self.chain[-1]
        new_block = Block(
            index=len(self.chain),
            previous_hash=previous_block.hash,
            data=data
        )
        self.chain.append(new_block)
    
    def print_chain(self):
        for block in self.chain:
            print(block)


if __name__ == "__main__":
    blockchain = Blockchain()
    
    blockchain.add_block("Transaksi: Ali -> Budi: 10 BTC")
    blockchain.add_block("Transaksi: Budi -> Citra: 5 BTC")
    blockchain.add_block("Transaksi: Citra -> Doni: 3 BTC")
    
    print("=== BLOCKCHAIN ===")
    blockchain.print_chain()
