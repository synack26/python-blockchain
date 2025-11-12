# STEP 9: INTERACTIVE BLOCKCHAIN SIMULATION
# Materi: Real-time multi-node mining dengan threading

import time
import hashlib
import threading
from copy import deepcopy
from queue import Queue, Empty
import sys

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
    
    def mine_block(self, difficulty, miner_name, stop_event, log_queue):
        """Mining dengan thread yang bisa di-stop dan logging"""
        target = "0" * difficulty
        
        while self.hash[:difficulty] != target:
            if stop_event.is_set():
                return False  # Mining dibatalkan
            
            self.nonce += 1
            self.hash = self.calculate_hash()
            
            # Log setiap 1000 iterasi untuk real-time feedback yang tidak terlalu cepat
            if self.nonce % 5000 == 0:
                log_queue.put({
                    'type': 'mining',
                    'miner': miner_name,
                    'nonce': self.nonce,
                    'hash': self.hash[:32]
                })
        
        self.miner = miner_name
        return True  # Mining berhasil
    
    def __str__(self):
        return f"Block #{self.index} | Miner: {self.miner} | Hash: {self.hash[:16]}... | Data: {self.data}"


class Blockchain:
    def __init__(self, difficulty=4):
        self.chain = []
        self.difficulty = difficulty
        self.lock = threading.Lock()
        self.create_genesis_block()
    
    def create_genesis_block(self):
        genesis_block = Block(0, "0", "Genesis Block")
        genesis_block.miner = "System"
        genesis_block.hash = genesis_block.calculate_hash()
        # Mine genesis block tanpa racing
        stop_event = threading.Event()
        log_queue = Queue()
        genesis_block.mine_block(self.difficulty, "System", stop_event, log_queue)
        self.chain.append(genesis_block)
    
    def add_block(self, block):
        """Thread-safe add block"""
        with self.lock:
            self.chain.append(block)
    
    def get_latest_block(self):
        with self.lock:
            return deepcopy(self.chain[-1])
    
    def get_chain_copy(self):
        with self.lock:
            return deepcopy(self.chain)
    
    def get_chain_length(self):
        with self.lock:
            return len(self.chain)
    
    def is_chain_valid(self):
        with self.lock:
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


class MiningNode:
    def __init__(self, name, blockchain, difficulty):
        self.name = name
        self.blockchain = blockchain
        self.difficulty = difficulty
        self.is_mining = False
        self.blocks_mined = 0
    
    def mine_new_block(self, data, result_queue, stop_event, log_queue):
        """Mining dalam thread terpisah"""
        self.is_mining = True
        
        # Get latest block
        previous_block = self.blockchain.get_latest_block()
        
        # Create new block
        new_block = Block(
            index=self.blockchain.get_chain_length(),
            previous_hash=previous_block.hash,
            data=data
        )
        
        # Log start
        log_queue.put({
            'type': 'start',
            'miner': self.name
        })
        
        # Start mining
        start_time = time.time()
        
        success = new_block.mine_block(self.difficulty, self.name, stop_event, log_queue)
        
        if success:
            mining_time = time.time() - start_time
            result_queue.put({
                'node': self.name,
                'block': new_block,
                'time': mining_time,
                'nonce': new_block.nonce
            })
        
        self.is_mining = False


class BlockchainNetwork:
    def __init__(self, difficulty=4):
        self.difficulty = difficulty
        self.blockchain = Blockchain(difficulty)
        self.nodes = []
        self.transaction_pool = []
        
        # Create 3 nodes
        for i in range(1, 4):
            node = MiningNode(f"Node-{i}", self.blockchain, difficulty)
            self.nodes.append(node)
    
    def add_transaction(self, transaction):
        """Add transaction to pool"""
        self.transaction_pool.append(transaction)
        print(f"\n💰 Transaction added: {transaction}")
    
    def start_mining_race(self, transaction_data):
        """Start mining race between all nodes"""
        print(f"\n{'='*70}")
        print(f"⛏️  MINING RACE STARTED")
        print(f"{'='*70}")
        print(f"Transaction: {transaction_data}")
        print(f"Difficulty: {self.difficulty} (hash must start with {'0'*self.difficulty})")
        print(f"Nodes racing: {', '.join([n.name for n in self.nodes])}")
        print(f"{'='*70}\n")
        
        result_queue = Queue()
        stop_event = threading.Event()
        log_queue = Queue()
        threads = []
        
        # Start logger thread
        logger_stop = threading.Event()
        logger_thread = threading.Thread(
            target=self._logger_worker,
            args=(log_queue, logger_stop)
        )
        logger_thread.start()
        
        # Start all nodes mining in parallel
        for node in self.nodes:
            thread = threading.Thread(
                target=node.mine_new_block,
                args=(transaction_data, result_queue, stop_event, log_queue)
            )
            thread.start()
            threads.append(thread)
        
        # Wait for first result
        winner_result = result_queue.get()
        
        # Stop other nodes
        stop_event.set()
        
        # Wait for all threads to finish
        for thread in threads:
            thread.join()
        
        # Stop logger
        logger_stop.set()
        logger_thread.join()
        
        # Clear the last line and display winner
        # print(f"\r{' '*70}\r", end='')  # Clear line
        print()
        print(f"\n{'='*70}")
        print(f"🏆 WINNER: {winner_result['node']}")
        print(f"{'='*70}")
        print(f"Nonce found: {winner_result['nonce']:,}")
        print(f"Mining time: {winner_result['time']:.3f} seconds")
        print(f"Hash: {winner_result['block'].hash}")
        print(f"{'='*70}\n")
        
        # Add winning block to blockchain
        self.blockchain.add_block(winner_result['block'])
        
        # Update winner's block count
        for node in self.nodes:
            if node.name == winner_result['node']:
                node.blocks_mined += 1
                break
        
        # Synchronize all nodes
        self.synchronize_nodes()
        
        return winner_result
    
    def _logger_worker(self, log_queue, stop_event):
        """Dedicated thread untuk printing - menghindari output tumpang tindih"""
        node_status = {
            'Node-1': {'nonce': 0, 'hash': '', 'active': False, 'started': False},
            'Node-2': {'nonce': 0, 'hash': '', 'active': False, 'started': False},
            'Node-3': {'nonce': 0, 'hash': '', 'active': False, 'started': False}
        }
        
        all_started = False

        print("🏁 All nodes started mining...", flush=True)
        
        while not stop_event.is_set():
            try:
                log_entry = log_queue.get(timeout=0.1)
                
                if log_entry['type'] == 'start':
                    miner = log_entry['miner']
                    node_status[miner]['active'] = True
                    node_status[miner]['started'] = True
                    
                    # Jangan print langsung, tunggu semua node start
                    # atau ada data mining yang masuk
                    
                    
                elif log_entry['type'] == 'mining':
                    miner = log_entry['miner']
                    node_status[miner]['nonce'] = log_entry['nonce']
                    node_status[miner]['hash'] = log_entry['hash']
                    
                    # Check if all nodes have started
                    if not all_started:
                        all_started = all(node_status[n]['started'] for n in ['Node-1', 'Node-2', 'Node-3'])
                        if all_started:
                            # Print start message once for all nodes
                            # print(" ")
                            pass
                    
                    # Build status line showing all active nodes
                    status_parts = []
                    for node in ['Node-1', 'Node-2', 'Node-3']:
                        if node_status[node]['active'] and node_status[node]['nonce'] > 0:
                            status_parts.append(
                                f"[{node}] {node_status[node]['nonce']:>6,} → {node_status[node]['hash'][:10]}"
                            )
                    
                    if status_parts:
                        status_line = " | ".join(status_parts)
                        # Pad to clear previous line, HANYA satu line
                        print(f"\r⛏️  {status_line:<120}", end='', flush=True)
                
            except Empty:
                continue
        
        # Drain remaining logs
        while not log_queue.empty():
            try:
                log_queue.get_nowait()
            except Empty:
                break
    
    def synchronize_nodes(self):
        """Synchronize blockchain across all nodes"""
        print("🔄 Synchronizing blockchain across all nodes...")
        time.sleep(0.5)
        
        for node in self.nodes:
            node.blockchain = self.blockchain
        
        print("✅ All nodes synchronized!\n")
    
    def display_ledger(self, node_name=None):
        """Display blockchain ledger"""
        if node_name:
            print(f"\n{'='*70}")
            print(f"📒 LEDGER: {node_name}")
            print(f"{'='*70}")
        else:
            print(f"\n{'='*70}")
            print(f"📒 BLOCKCHAIN LEDGER (All Nodes)")
            print(f"{'='*70}")
        
        chain = self.blockchain.get_chain_copy()
        
        print(f"Chain Length: {len(chain)} blocks")
        print(f"Chain Valid: {'✅ YES' if self.blockchain.is_chain_valid() else '❌ NO'}")
        print(f"Difficulty: {self.difficulty}")
        print(f"{'='*70}\n")
        
        for block in chain:
            print(f"Block #{block.index}")
            print(f"  Miner: {block.miner}")
            print(f"  Data: {block.data}")
            print(f"  Hash: {block.hash}")
            print(f"  Previous Hash: {block.previous_hash}")
            print(f"  Nonce: {block.nonce:,}")
            print(f"  Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(block.timestamp))}")
            print(f"{'-'*70}")
        
        print()
    
    def display_node_stats(self):
        """Display statistics for all nodes"""
        print(f"\n{'='*70}")
        print(f"📊 NODE STATISTICS")
        print(f"{'='*70}")
        
        total_blocks = len(self.blockchain.chain) - 1  # Exclude genesis
        
        for node in self.nodes:
            percentage = (node.blocks_mined / total_blocks * 100) if total_blocks > 0 else 0
            status = "⛏️ Mining..." if node.is_mining else "💤 Idle"
            print(f"{node.name}: {node.blocks_mined} blocks mined ({percentage:.1f}%) - {status}")
        
        print(f"{'='*70}\n")


def clear_screen():
    """Clear terminal screen"""
    print("\033[2J\033[H", end="")


def display_menu():
    """Display interactive menu"""
    print(f"\n{'='*70}")
    print(f"🔗 INTERACTIVE BLOCKCHAIN SIMULATION")
    print(f"{'='*70}")
    print("1. Add Transaction (Start Mining Race)")
    print("2. View Full Ledger (All Nodes)")
    print("3. View Node-1 Ledger")
    print("4. View Node-2 Ledger")
    print("5. View Node-3 Ledger")
    print("6. View Node Statistics")
    print("7. View Blockchain Info")
    print("8. Change Difficulty")
    print("9. Clear Screen")
    print("0. Exit")
    print(f"{'='*70}")


def display_blockchain_info(network):
    """Display blockchain information"""
    print(f"\n{'='*70}")
    print(f"ℹ️  BLOCKCHAIN INFORMATION")
    print(f"{'='*70}")
    print(f"Total Blocks: {network.blockchain.get_chain_length()}")
    print(f"Chain Valid: {'✅ YES' if network.blockchain.is_chain_valid() else '❌ NO'}")
    print(f"Difficulty: {network.difficulty}")
    print(f"Active Nodes: {len(network.nodes)}")
    print(f"Latest Block Hash: {network.blockchain.get_latest_block().hash[:32]}...")
    print(f"Transactions Pending: {len(network.transaction_pool)}")
    print(f"{'='*70}\n")


def main():
    """Main interactive program"""
    print(f"\n{'='*70}")
    print(f"🚀 INITIALIZING BLOCKCHAIN NETWORK")
    print(f"{'='*70}\n")
    
    # Initialize network with 3 nodes
    print("Creating blockchain network...")
    network = BlockchainNetwork(difficulty=4)
    
    print(f"✅ Network initialized with {len(network.nodes)} nodes")
    print(f"✅ Genesis block created")
    print(f"✅ Difficulty set to {network.difficulty}\n")
    
    # Main loop
    while True:
        display_menu()
        
        try:
            choice = input("\n👉 Enter your choice: ").strip()
            
            if choice == "1":
                # Add transaction
                print(f"\n{'='*70}")
                print("💸 NEW TRANSACTION")
                print(f"{'='*70}")
                sender = input("From: ").strip()
                receiver = input("To: ").strip()
                amount = input("Amount: ").strip()
                
                if sender and receiver and amount:
                    transaction = f"TX: {sender} -> {receiver}: {amount} BTC"
                    network.start_mining_race(transaction)
                else:
                    print("❌ Invalid transaction data!")
            
            elif choice == "2":
                # View full ledger
                network.display_ledger()
            
            elif choice == "3":
                # View Node-1 ledger
                network.display_ledger("Node-1")
            
            elif choice == "4":
                # View Node-2 ledger
                network.display_ledger("Node-2")
            
            elif choice == "5":
                # View Node-3 ledger
                network.display_ledger("Node-3")
            
            elif choice == "6":
                # View node statistics
                network.display_node_stats()
            
            elif choice == "7":
                # View blockchain info
                display_blockchain_info(network)
            
            elif choice == "8":
                # Change difficulty
                print(f"\nCurrent difficulty: {network.difficulty}")
                new_diff = input("Enter new difficulty (2-7): ").strip()
                try:
                    new_diff = int(new_diff)
                    if 2 <= new_diff <= 7:
                        network.difficulty = new_diff
                        for node in network.nodes:
                            node.difficulty = new_diff
                        print(f"✅ Difficulty changed to {new_diff}")
                    else:
                        print("❌ Difficulty must be between 2 and 5!")
                except ValueError:
                    print("❌ Invalid input!")
            
            elif choice == "9":
                # Clear screen
                clear_screen()
            
            elif choice == "0":
                # Exit
                print("\n👋 Exiting blockchain simulation...")
                print("Final statistics:")
                network.display_node_stats()
                break
            
            else:
                print("❌ Invalid choice! Please try again.")
        
        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted by user")
            print("Final statistics:")
            network.display_node_stats()
            break
        except Exception as e:
            print(f"❌ Error: {e}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Blockchain simulation terminated.")
        sys.exit(0)
