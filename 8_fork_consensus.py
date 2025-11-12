# STEP 8: FORK & CONSENSUS
# Materi: Menangani fork dalam blockchain dan resolusi consensus

import time
import hashlib
from copy import deepcopy

class Block:
    def __init__(self, index, previous_hash, data):
        self.index = index
        self.previous_hash = previous_hash
        self.data = data
        self.timestamp = time.time()
        self.nonce = 0
        self.hash = self.calculate_hash()
        self.miner = None
    
    def calculate_hash(self):
        block_string = f"{self.index}{self.previous_hash}{self.data}{self.timestamp}{self.nonce}"
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def mine_block(self, difficulty, miner_name):
        target = "0" * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
            # Real-time update
            print(f"\r[{miner_name}] Mining... Nonce: {self.nonce:,} | Hash: {self.hash[:32]}...", end="", flush=True)
        self.miner = miner_name
        print(f"\r[{miner_name}] ✓ Mined! Nonce: {self.nonce:,} | Hash: {self.hash[:32]}..." + " "*20)

    def __str__(self):
        return f"Block #{self.index} | Miner: {self.miner} | Data: {self.data[:30]}... | Hash: {self.hash[:16]}..."


class Blockchain:
    def __init__(self, difficulty=4):
        self.chain = []
        self.difficulty = difficulty
        self.create_genesis_block()
    
    def create_genesis_block(self):
        genesis_block = Block(0, "0", "Genesis Block")
        genesis_block.mine_block(self.difficulty, "System")
        self.chain.append(genesis_block)
    
    def mine_new_block(self, data, miner_name):
        previous_block = self.chain[-1]
        new_block = Block(
            index=len(self.chain),
            previous_hash=previous_block.hash,
            data=data
        )
        new_block.mine_block(self.difficulty, miner_name)
        self.chain.append(new_block)
        return new_block
    
    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            if current_block.hash != current_block.calculate_hash():
                return False
            
            if current_block.previous_hash != previous_block.hash:
                return False
            
            if not current_block.hash.startswith("0" * self.difficulty):
                return False
        
        return True
    
    def get_latest_block(self):
        return self.chain[-1]
    
    def get_chain_length(self):
        return len(self.chain)
    
    def get_chain_hash(self):
        # Unique identifier untuk chain
        return self.chain[-1].hash if self.chain else "0"


class Node:
    def __init__(self, name):
        self.name = name
        self.blockchain = None
        self.peers = []
    
    def create_blockchain(self, difficulty=4):
        self.blockchain = Blockchain(difficulty)
    
    def mine_block(self, data, broadcast=True):
        if self.blockchain:
            print(f"[{self.name}] ⛏️  Mining: {data[:40]}...")
            block = self.blockchain.mine_new_block(data, self.name)
            
            if broadcast:
                self.broadcast_block(block)
            
            return block
        return None
    
    def connect_to_peer(self, peer):
        if peer not in self.peers:
            self.peers.append(peer)
    
    def broadcast_block(self, block):
        for peer in self.peers:
            peer.receive_block(block, self.name)
    
    def receive_block(self, block, from_node):
        # Cek apakah block valid untuk chain kita
        if block.previous_hash == self.blockchain.get_latest_block().hash:
            self.blockchain.chain.append(block)
            print(f"[{self.name}] ← Received block #{block.index} from {from_node}")
        else:
            print(f"[{self.name}] ⚠️  Block #{block.index} from {from_node} doesn't fit (possible fork)")
    
    def resolve_conflicts(self):
        # Longest chain rule
        new_chain = None
        max_length = self.blockchain.get_chain_length()
        
        for peer in self.peers:
            peer_length = peer.blockchain.get_chain_length()
            
            if peer_length > max_length and peer.blockchain.is_chain_valid():
                max_length = peer_length
                new_chain = peer.blockchain
        
        if new_chain:
            self.blockchain = deepcopy(new_chain)
            print(f"[{self.name}] 🔄 Chain replaced (now length: {max_length})")
            return True
        
        return False
    
    def print_chain_summary(self):
        length = self.blockchain.get_chain_length()
        latest_hash = self.blockchain.get_chain_hash()[:10]
        print(f"  {self.name}: Length={length}, Latest Hash={latest_hash}..., Valid={'✅' if self.blockchain.is_chain_valid() else '❌'}")
    
    def print_full_chain(self):
        print(f"\n{'='*70}")
        print(f"{self.name}'s BLOCKCHAIN (Length: {self.blockchain.get_chain_length()})")
        print(f"{'='*70}")
        for block in self.blockchain.chain:
            print(block)
        print(f"{'='*70}\n")


def simulate_fork_scenario():
    print("="*70)
    print("SIMULATION: BLOCKCHAIN FORK & CONSENSUS")
    print("="*70)
    
    # Setup: 4 nodes
    print("\n1️⃣  SETUP: Creating 4 nodes")
    print("-"*70)
    node1 = Node("Node-1")
    node2 = Node("Node-2")
    node3 = Node("Node-3")
    node4 = Node("Node-4")
    
    # Semua node mulai dengan genesis block yang sama
    node1.create_blockchain(difficulty=4)
    node2.blockchain = deepcopy(node1.blockchain)
    node3.blockchain = deepcopy(node1.blockchain)
    node4.blockchain = deepcopy(node1.blockchain)
    
    # Connect nodes
    node1.connect_to_peer(node2)
    node1.connect_to_peer(node3)
    node1.connect_to_peer(node4)
    
    node2.connect_to_peer(node1)
    node2.connect_to_peer(node3)
    node2.connect_to_peer(node4)
    
    node3.connect_to_peer(node1)
    node3.connect_to_peer(node2)
    node3.connect_to_peer(node4)
    
    node4.connect_to_peer(node1)
    node4.connect_to_peer(node2)
    node4.connect_to_peer(node3)
    
    print("✓ All nodes initialized with same genesis block")
    print("✓ Network fully connected")
    
    # Status awal
    print("\n2️⃣  INITIAL STATE")
    print("-"*70)
    node1.print_chain_summary()
    node2.print_chain_summary()
    node3.print_chain_summary()
    node4.print_chain_summary()
    
    # Normal mining
    print("\n3️⃣  NORMAL MINING")
    print("-"*70)
    node1.mine_block("TX: Alice -> Bob: 10 BTC")
    node2.mine_block("TX: Bob -> Charlie: 5 BTC")
    
    print("\nStatus after normal mining:")
    node1.print_chain_summary()
    node2.print_chain_summary()
    node3.print_chain_summary()
    node4.print_chain_summary()
    
    # FORK SCENARIO: Network split
    print("\n4️⃣  FORK SCENARIO: Network Split!")
    print("-"*70)
    print("⚠️  Network splits into 2 groups:")
    print("   Group A: Node-1, Node-2")
    print("   Group B: Node-3, Node-4")
    print()
    
    # Group A: Node 1 dan 2 mine blocks (tanpa broadcast ke Group B)
    print("Group A mining:")
    block_a1 = node1.mine_block("TX-A1: Charlie -> Dave: 3 BTC", broadcast=False)
    node2.blockchain.chain.append(block_a1)  # Manual sync dalam group
    
    block_a2 = node2.mine_block("TX-A2: Dave -> Eve: 2 BTC", broadcast=False)
    node1.blockchain.chain.append(block_a2)  # Manual sync dalam group
    
    print("\nGroup B mining:")
    block_b1 = node3.mine_block("TX-B1: Charlie -> Frank: 8 BTC", broadcast=False)
    node4.blockchain.chain.append(block_b1)  # Manual sync dalam group
    
    block_b2 = node4.mine_block("TX-B2: Frank -> George: 4 BTC", broadcast=False)
    node3.blockchain.chain.append(block_b2)  # Manual sync dalam group
    
    block_b3 = node3.mine_block("TX-B3: George -> Henry: 1 BTC", broadcast=False)
    node4.blockchain.chain.append(block_b3)  # Manual sync dalam group
    
    # Status setelah fork
    print("\n5️⃣  STATUS AFTER FORK (2 Different Chains!)")
    print("-"*70)
    node1.print_chain_summary()
    node2.print_chain_summary()
    node3.print_chain_summary()
    node4.print_chain_summary()
    
    # Show different chains
    node1.print_full_chain()
    node3.print_full_chain()
    
    # Consensus resolution
    print("\n6️⃣  CONSENSUS RESOLUTION (Longest Chain Rule)")
    print("-"*70)
    print("Network reconnected! Resolving conflicts...\n")
    
    # Semua node resolve conflicts
    node1.resolve_conflicts()
    node2.resolve_conflicts()
    node3.resolve_conflicts()
    node4.resolve_conflicts()
    
    print("\n7️⃣  FINAL STATE AFTER CONSENSUS")
    print("-"*70)
    node1.print_chain_summary()
    node2.print_chain_summary()
    node3.print_chain_summary()
    node4.print_chain_summary()
    
    # Verify all chains are same
    print("\n8️⃣  VERIFICATION")
    print("-"*70)
    chain1_hash = node1.blockchain.get_chain_hash()
    chain2_hash = node2.blockchain.get_chain_hash()
    chain3_hash = node3.blockchain.get_chain_hash()
    chain4_hash = node4.blockchain.get_chain_hash()
    
    all_same = (chain1_hash == chain2_hash == chain3_hash == chain4_hash)
    
    print(f"All nodes have same chain: {'✅ YES' if all_same else '❌ NO'}")
    print(f"Final chain length: {node1.blockchain.get_chain_length()}")
    print(f"Final chain hash: {chain1_hash[:20]}...")
    
    # Final chain
    node1.print_full_chain()
    
    print("\n💡 KEY CONCEPTS:")
    print("="*70)
    print("1. FORK: Terjadi ketika 2 miner mining block yang berbeda secara bersamaan")
    print("2. LONGEST CHAIN RULE: Chain terpanjang yang valid akan diterima network")
    print("3. ORPHAN BLOCKS: Block di chain pendek akan ditinggalkan")
    print("4. CONSENSUS: Semua node akhirnya sepakat pada chain yang sama")
    print("5. DECENTRALIZATION: Tidak ada authority central, network self-organize")


if __name__ == "__main__":
    simulate_fork_scenario()
