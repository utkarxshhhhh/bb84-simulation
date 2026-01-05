import random
import argparse
from typing import List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

class Basis(Enum):
    RECTILINEAR = "+"  # 0 or 1
    DIAGONAL = "x"     # +45 or -45

@dataclass
class Qubit:
    """Represents a single qubit in the simulation."""
    value: int          # The bit value (0 or 1)
    basis: Basis        # The basis it was prepared in (Rectilinear or Diagonal)
    
    # In a real quantum system, you can't just 'read' these properties.
    # We store them for simulation purposes.

    def measure(self, measurement_basis: Basis) -> int:
        """
        Simulate the measurement of the qubit in a specific basis.
        Returns the measured bit value (0 or 1).
        If the measurement basis matches the preparation basis, the result is deterministic.
        If bases are different, the result is random (50/50).
        """
        if self.basis == measurement_basis:
            return self.value
        else:
            # Random result if bases mismatch
            return random.randint(0, 1)

class Player:
    def __init__(self, name: str):
        self.name = name
        self.bits: List[int] = []
        self.bases: List[Basis] = []
        self.sifted_key: List[int] = []

    def generate_random_bits(self, n: int):
        self.bits = [random.randint(0, 1) for _ in range(n)]

    def generate_random_bases(self, n: int):
        self.bases = [random.choice(list(Basis)) for _ in range(n)]

class Alice(Player):
    def prepare_qubits(self) -> List[Qubit]:
        qubits = []
        for bit, basis in zip(self.bits, self.bases):
            qubits.append(Qubit(bit, basis))
        return qubits

class Bob(Player):
    def measure_qubits(self, incoming_qubits: List[Qubit]):
        self.bits = []
        for qubit, basis in zip(incoming_qubits, self.bases):
            measured_bit = qubit.measure(basis)
            self.bits.append(measured_bit)

class Eve:
    def intercept_and_resend(self, qubits: List[Qubit]) -> List[Qubit]:
        """
        Eve intercepts qubits, measures them in a random basis, 
        and sends new qubits based on her measurement.
        """
        intercepted_qubits = []
        # Eve chooses random bases to measure the intercepted qubits
        eve_bases = [random.choice(list(Basis)) for _ in range(len(qubits))]
        
        for qubit, basis in zip(qubits, eve_bases):
            # Measure
            measured_bit = qubit.measure(basis)
            # Create a NEW qubit based on measurement to send to Bob
            # This is where the state collapses/changes
            intercepted_qubits.append(Qubit(measured_bit, basis))
            
        print(f"[{self.__class__.__name__}] Intercepted {len(qubits)} qubits, measured and resent them.")
        return intercepted_qubits

def run_simulation(n_qubits: int, eavesdropper: bool):
    print(f"--- Starting BB84 Simulation (n={n_qubits}, Eve={'Present' if eavesdropper else 'Absent'}) ---")
    
    # 1. Setup Alice
    alice = Alice("Alice")
    alice.generate_random_bits(n_qubits)
    alice.generate_random_bases(n_qubits)
    
    print(f"1. Alice generates {n_qubits} random bits and bases.")
    # In a real app we might not print these secrets, but for sim it's useful
    # print(f"   Alice Bits:  {alice.bits}")
    # print(f"   Alice Bases: {[b.value for b in alice.bases]}")

    # 2. Alice prepares qubits
    qubits = alice.prepare_qubits()
    print("2. Alice sends qubits to Bob...")

    # 3. Channel (with optional Eve)
    if eavesdropper:
        eve = Eve()
        print("   ! ALERT: Eve is intercepting the channel !")
        qubits = eve.intercept_and_resend(qubits)

    # 4. Bob prepares to measure
    bob = Bob("Bob")
    bob.generate_random_bases(n_qubits)
    print("3. Bob chooses measurement bases.")
    # print(f"   Bob Bases:   {[b.value for b in bob.bases]}")

    # 5. Bob measures incoming qubits
    bob.measure_qubits(qubits)
    print("4. Bob measures the qubits.")
    # print(f"   Bob Results: {bob.bits}")

    # 6. Sifting Process (Alice and Bob compare bases over public channel)
    print("5. Sifting: Alice and Bob publicly match their bases.")
    alice_key = []
    bob_key = []
    
    match_indices = []
    for i in range(n_qubits):
        if alice.bases[i] == bob.bases[i]:
            alice_key.append(alice.bits[i])
            bob_key.append(bob.bits[i])
            match_indices.append(i)
            
    print(f"   Bases matched for {len(match_indices)} qubits (approx 50%).")
    
    # 7. Check Error Rate (QBER)
    # In a real scenario, they would sacrifice a subset of the key to check this.
    # Here we can just compare the entire sifted keys for the simulation stats.
    if len(alice_key) == 0:
        print("   No bases matched! Scale up n_qubits.")
        return

    errors = 0
    for a, b in zip(alice_key, bob_key):
        if a != b:
            errors += 1
            
    qber = errors / len(alice_key)
    print(f"6. Analysis:")
    print(f"   Sifted Key Length: {len(alice_key)}")
    print(f"   Errors Found:      {errors}")
    print(f"   QBER (Error Rate): {qber:.2%}")

    if eavesdropper:
        print("\n   > Expectation with Eve: QBER should be around 25%.")
    else:
        print("\n   > Expectation without Eve: QBER should be 0%.")
        
    if qber > 0.0:
        print("\n   ** EAVESDROPPER DETECTED / NOISE ON CHANNEL **")
        print("   The key is discarded.")
    else:
        print("\n   ** SECURE KEY ESTABLISHED **")
        # print(f"   Final Key: {alice_key}")

def main():
    parser = argparse.ArgumentParser(description="Simulate BB84 Protocol")
    parser.add_argument("-n", "--qubits", type=int, default=20, help="Number of qubits to simulate")
    parser.add_argument("--eve", action="store_true", help="Enable Eve (Eavesdropper)")
    
    args = parser.parse_args()
    
    run_simulation(args.qubits, args.eve)

if __name__ == "__main__":
    main()
