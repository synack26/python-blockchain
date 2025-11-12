# 🔗 Blockchain Workshop - Python Hands-On

Materi pembelajaran blockchain dari dasar hingga simulasi network interaktif.

---

## 📚 Daftar Materi

### **Step 1: Block** (`1_block.py`)

**Konsep**: Struktur dasar Block

- Block memiliki: `index`, `previous_hash`, `data`, `timestamp`, `nonce`, `hash`
- Block adalah unit fundamental dalam blockchain

```bash
python3 1_block.py
```

---

### **Step 2: Blockchain** (`2_blockchain.py`)

**Konsep**: Menghubungkan Block menjadi Chain

- Genesis Block: Block pertama dengan `previous_hash = "0"`
- Setiap block baru menggunakan hash block sebelumnya
- Membentuk rantai (chain) yang saling terhubung

```bash
python3 2_blockchain.py
```

---

### **Step 3: Hashing SHA-256** (`3_hashing.py`)

**Konsep**: Implementasi hash untuk keamanan

- Hash dihitung dari: `index + previous_hash + data + timestamp + nonce`
- Menggunakan SHA-256 (cryptographic hash function)
- Hash bersifat: deterministic, irreversible, collision-resistant

```bash
python3 3_hashing.py
```

---

### **Step 4: Proof of Work (PoW)** (`4_pow.py`)

**Konsep**: Mining dengan difficulty

- Hash harus diawali dengan sejumlah "0" (difficulty)
- Miner mencoba berbagai `nonce` hingga menemukan hash yang valid
- Semakin tinggi difficulty, semakin lama proses mining
- **Difficulty 2**: Hash harus `00...`
- **Difficulty 5**: Hash harus `00000...`

```bash
python3 4_pow.py
```

---

### **Step 5: Mining** (`5_mining.py`)

**Konsep**: Proses mining dengan visualisasi real-time

- Menampilkan proses pencarian nonce secara real-time
- Tracking waktu mining
- Demonstrasi computational cost dari PoW

```bash
python3 5_mining.py
```

---

### **Step 6: Validasi Chain** (`6_validation.py`)

**Konsep**: Validasi integritas blockchain

- **Validasi 1**: Hash block sekarang harus valid
- **Validasi 2**: `previous_hash` harus sesuai dengan hash block sebelumnya
- **Validasi 3**: Proof of Work terpenuhi (hash sesuai difficulty)
- Simulasi serangan: Mengubah data → Blockchain terdeteksi invalid
- **Immutability**: Setiap perubahan akan terdeteksi

```bash
python3 6_validation.py
```

---

### **Step 7: Network** (`7_network.py`)

**Konsep**: Simulasi jaringan multi-node

- Multiple nodes dengan copy blockchain masing-masing
- Node mining dan broadcast block ke network
- Node dapat sync dengan node lain
- Node offline dapat catch up dengan sync

```bash
python3 7_network.py
```

**Key Points**:

- Setiap node punya copy blockchain yang sama
- Broadcasting untuk distribusi block baru
- Synchronization untuk konsistensi data

---

### **Step 8: Fork & Consensus** (`8_fork_consensus.py`)

**Konsep**: Menangani fork dan resolusi consensus

- **Fork**: Dua chain berbeda dari satu parent block
- Terjadi saat network split atau mining simultan
- **Consensus Rule**: Longest valid chain wins
- Semua node adopt chain terpanjang
- Chain pendek di-abandon

```bash
python3 8_fork_consensus.py
```

**Skenario**:

1. Network split → Group A & Group B mining terpisah
2. Group A: 2 block tambahan
3. Group B: 3 block tambahan (lebih panjang)
4. Network reconnect → Semua node adopt chain Group B

---

### **Step 9: Interactive Blockchain** (`9_interactive_blockchain.py`)

**Konsep**: Real-time multi-node mining dengan threading

- 3 nodes mining secara parallel (race condition)
- Thread-safe blockchain operations
- Real-time mining visualization
- Interactive menu system

```bash
python3 9_interactive_blockchain.py
```

**Fitur**:

- ⛏️ Mining race: 3 nodes berkompetisi mining block
- 📊 Node statistics: Track blocks mined per node
- 📒 Blockchain ledger: View full chain
- 🔄 Auto-sync: Winner's block broadcast ke semua node
- ⚙️ Adjustable difficulty

**Menu**:

1. Add Transaction → Start mining race
2. View Ledger (All Nodes)
   3-5. View individual node ledger
3. Node statistics
4. Blockchain info
5. Change difficulty
6. Clear screen
7. Exit

---

## 🎯 Learning Path

```
Block → Blockchain → Hashing → PoW → Mining
  ↓
Validation → Network → Fork/Consensus → Interactive
```

---

## 💡 Key Concepts Summary

| Concept           | Description                                       |
| ----------------- | ------------------------------------------------- |
| **Block**         | Unit data dengan index, hash, previous_hash, data |
| **Blockchain**    | Rantai block yang saling terhubung                |
| **Hash**          | SHA-256 untuk integritas & keamanan               |
| **Proof of Work** | Mekanisme consensus dengan computational cost     |
| **Mining**        | Proses mencari nonce untuk hash valid             |
| **Validation**    | Verifikasi integritas chain                       |
| **Network**       | Multi-node dengan distributed ledger              |
| **Fork**          | Diverging chains dari satu parent                 |
| **Consensus**     | Longest chain rule untuk resolusi fork            |
| **Immutability**  | Data tidak bisa diubah tanpa terdeteksi           |

---

## 🚀 Quick Start

```bash
# Run semua step secara berurutan
for i in {1..8}; do
    echo "=== Running Step $i ==="
    python3 ${i}_*.py
    echo ""
done

# Interactive simulation
python3 9_interactive_blockchain.py
```

---

## 📝 Notes

- **Difficulty default**:

  - Step 1-6: Difficulty 2-3 (cepat untuk demo)
  - Step 7-8: Difficulty 4-5 (moderate)
  - Step 9: Difficulty 4 (adjustable)

- **Performance**: Semakin tinggi difficulty, semakin lama mining

  - Difficulty 2: ~instant
  - Difficulty 4: 1-5 detik
  - Difficulty 5: 5-30 detik
  - Difficulty 6+: 30+ detik

- **Threading**: Step 9 menggunakan Python threading untuk parallel mining

---

## 🔍 Real-World Connection

Konsep ini digunakan di:

- **Bitcoin**: PoW with SHA-256, difficulty adjustment every 2016 blocks
- **Ethereum** (legacy): PoW before transitioning to PoS
- **Mining pools**: Multiple nodes collaborate untuk mining
- **51% attack**: Importance of network distribution
- **Chain reorganization**: Fork resolution in production

---

**Author**: Blockchain Workshop 2025  
**Language**: Python 3.10+  
**Dependencies**: `hashlib`, `time`, `threading`, `queue`
