# STEP 7: NETWORK - MULTIPLE NODES
# Materi: Simulasi jaringan blockchain dengan banyak node

import time
import hashlib
import random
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
        print(f"\r[{miner_name}] ✓ Block #{self.index} mined! Nonce: {self.nonce:,}" + " "*50)

    def __str__(self):
        return f"Block #{self.index} | Miner: {self.miner} | Hash: {self.hash[:16]}..."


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


class Node:
    def __init__(self, name):
        self.name = name
        self.blockchain = None
        self.peers = []
    
    def create_blockchain(self, difficulty=4):
        self.blockchain = Blockchain(difficulty)
        print(f"[{self.name}] Blockchain initialized")
    
    def mine_block(self, data):
        if self.blockchain:
            start_time = time.time()
            block = self.blockchain.mine_new_block(data, self.name)
            mining_time = time.time() - start_time
            print(f"[{self.name}] ⏱️  Mining time: {mining_time:.2f}s")
            return block
        return None
    
    def connect_to_peer(self, peer):
        if peer not in self.peers:
            self.peers.append(peer)
            print(f"[{self.name}] Connected to {peer.name}")
    
    def broadcast_block(self, block):
        print(f"\n[{self.name}] Broadcasting block #{block.index} to network...")
        for peer in self.peers:
            peer.receive_block(block, self.name)
    
    def receive_block(self, block, from_node):
        print(f"[{self.name}] Received block #{block.index} from {from_node}")
        
        # Validasi block
        if block.previous_hash == self.blockchain.get_latest_block().hash:
            self.blockchain.chain.append(block)
            print(f"[{self.name}] ✓ Block #{block.index} added to chain")
        else:
            print(f"[{self.name}] ✗ Block rejected (invalid previous_hash)")
    
    def sync_chain(self, peer):
        print(f"\n[{self.name}] Syncing chain with {peer.name}...")
        
        my_length = self.blockchain.get_chain_length()
        peer_length = peer.blockchain.get_chain_length()
        
        print(f"[{self.name}] My chain length: {my_length}")
        print(f"[{self.name}] {peer.name} chain length: {peer_length}")
        
        # Longest chain rule
        if peer_length > my_length and peer.blockchain.is_chain_valid():
            self.blockchain = deepcopy(peer.blockchain)
            print(f"[{self.name}] ✓ Chain replaced with {peer.name}'s chain")
        else:
            print(f"[{self.name}] ✓ Chain is up to date")
    
    def print_chain(self):
        print(f"\n{'='*50}")
        print(f"{self.name}'s BLOCKCHAIN")
        print(f"{'='*50}")
        for block in self.blockchain.chain:
            print(block)
        print(f"{'='*50}")
        print(f"Chain Valid: {'✅ YES' if self.blockchain.is_chain_valid() else '❌ NO'}")
        print(f"Chain Length: {self.blockchain.get_chain_length()}")


class Network:
    def __init__(self):
        self.nodes = []
    
    def add_node(self, node):
        self.nodes.append(node)
        print(f"✓ Node '{node.name}' joined the network")
    
    def connect_all_nodes(self):
        print(f"\n{'='*50}")
        print("CONNECTING ALL NODES")
        print(f"{'='*50}")
        
        for i, node in enumerate(self.nodes):
            for j, peer in enumerate(self.nodes):
                if i != j:
                    node.connect_to_peer(peer)
    
    def print_network_status(self):
        print(f"\n{'='*50}")
        print("NETWORK STATUS")
        print(f"{'='*50}")
        print(f"Total Nodes: {len(self.nodes)}")
        
        for node in self.nodes:
            length = node.blockchain.get_chain_length() if node.blockchain else 0
            valid = node.blockchain.is_chain_valid() if node.blockchain else False
            print(f"  {node.name}: Chain Length = {length}, Valid = {'✅' if valid else '❌'}")


if __name__ == "__main__":
    print("="*60)
    print("BLOCKCHAIN NETWORK SIMULATION")
    print("="*60)
    
    # Membuat network
    network = Network()
    
    # Membuat 4 nodes
    node_a = Node("Node-A")
    node_b = Node("Node-B")
    node_c = Node("Node-C")
    node_d = Node("Node-D")
    
    # Nodes join network
    print("\n1. NODES JOINING NETWORK")
    print("-"*60)
    network.add_node(node_a)
    network.add_node(node_b)
    network.add_node(node_c)
    network.add_node(node_d)
    
    # Node A membuat blockchain pertama
    print("\n2. NODE-A CREATES GENESIS BLOCKCHAIN")
    print("-"*60)
    node_a.create_blockchain(difficulty=4)
    
    # Connect all nodes
    network.connect_all_nodes()
    
    # Node lain sync dengan Node A
    print("\n3. OTHER NODES SYNC WITH NODE-A")
    print("-"*60)
    node_b.blockchain = deepcopy(node_a.blockchain)
    print(f"[Node-B] Synced with Node-A")
    node_c.blockchain = deepcopy(node_a.blockchain)
    print(f"[Node-C] Synced with Node-A")
    node_d.blockchain = deepcopy(node_a.blockchain)
    print(f"[Node-D] Synced with Node-A")
    
    network.print_network_status()
    
    # Simulasi mining dan broadcasting
    print("\n4. MINING AND BROADCASTING")
    print("-"*60)
    
    # Node B mines block 1
    block1 = node_b.mine_block("Transaksi: Ali -> Budi: 10 BTC")
    node_b.broadcast_block(block1)
    
    # Node C mines block 2
    block2 = node_c.mine_block("Transaksi: Budi -> Citra: 5 BTC")
    node_c.broadcast_block(block2)
    
    # Node A mines block 3
    block3 = node_a.mine_block("Transaksi: Citra -> Doni: 3 BTC")
    node_a.broadcast_block(block3)
    
    network.print_network_status()
    
    # Simulasi Node D offline dan ketinggalan
    print("\n5. SIMULATION: NODE-D WAS OFFLINE")
    print("-"*60)
    
    # Node D ketinggalan, hapus beberapa block
    node_d.blockchain.chain = node_d.blockchain.chain[:2]
    print(f"[Node-D] Was offline, chain length: {node_d.blockchain.get_chain_length()}")
    
    # Node D sync dengan node lain
    node_d.sync_chain(node_a)
    
    network.print_network_status()
    
    # Tampilkan blockchain dari berbagai node
    print("\n6. BLOCKCHAIN FROM DIFFERENT NODES")
    print("-"*60)
    node_a.print_chain()
    node_b.print_chain()
    
    print("\n💡 Key Concepts:")
    print("- Setiap node punya copy blockchain yang sama")
    print("- Node mining, lalu broadcast ke network")
    print("- Longest valid chain wins (consensus)")
    print("- Node offline bisa sync dengan node lain")
