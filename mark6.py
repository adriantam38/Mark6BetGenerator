"""
17 Mark 6 Lottery Bets Generator

This program generates 17 lottery bets (each bet is 6 distinct numbers from 1-49)
following a specific combinatorial plan with strict constraints.

Construction Plan:
- Bets 1-8: Use 48 distinct numbers, partitioned into 8 disjoint bets of 6 numbers each
- Bet 9: Contains the unused 49th number (r) plus 5 arbitrary numbers (A5)
- Bets 10-16: Use 42 numbers (excluding A5) partitioned into 7 disjoint bets
- Bet 17: Contains 2 leftover numbers from bets 10-16 plus 4 other numbers
"""

import random
from typing import List, Set, Optional, Tuple


class Mark6BetGenerator:
    """Generator for 17 Mark 6 lottery bets following specific combinatorial rules."""
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize the generator.
        
        Args:
            seed: Random seed for reproducibility (None for non-deterministic)
        """
        self.seed = seed
        if seed is not None:
            random.seed(seed)
        
        self.all_numbers = set(range(1, 50))  # Numbers 1-49
        self.bets: List[List[int]] = []
        
    def validate_bet(self, bet: List[int], bet_number: int) -> None:
        """Validate that a bet contains exactly 6 distinct numbers in range 1-49."""
        if len(bet) != 6:
            raise ValueError(f"Bet {bet_number} must contain exactly 6 numbers, got {len(bet)}")
        if len(set(bet)) != 6:
            raise ValueError(f"Bet {bet_number} contains duplicate numbers: {bet}")
        if not all(1 <= n <= 49 for n in bet):
            raise ValueError(f"Bet {bet_number} contains numbers outside range 1-49: {bet}")
    
    def generate_bets_1_to_8(self, numbers_48: Optional[List[int]] = None) -> Tuple[List[List[int]], int]:
        """
        Generate bets 1-8: 8 disjoint bets using 48 distinct numbers.
        
        Args:
            numbers_48: Optional list of 48 specific numbers to use
            
        Returns:
            Tuple of (list of 8 bets, the single unused number r)
        """
        if numbers_48 is None:
            # Randomly select 48 numbers from 1-49
            numbers_48 = random.sample(list(self.all_numbers), 48)
        else:
            # Validate provided numbers
            if len(numbers_48) != 48:
                raise ValueError(f"Must provide exactly 48 numbers, got {len(numbers_48)}")
            if len(set(numbers_48)) != 48:
                raise ValueError("The 48 numbers must be distinct")
            if not all(1 <= n <= 49 for n in numbers_48):
                raise ValueError("All numbers must be in range 1-49")
        
        # Find the unused number (r)
        used_set = set(numbers_48)
        unused = list(self.all_numbers - used_set)
        if len(unused) != 1:
            raise ValueError(f"Expected exactly 1 unused number, got {len(unused)}")
        r = unused[0]
        
        # Shuffle and partition into 8 bets of 6 numbers each
        numbers_48_shuffled = numbers_48.copy()
        random.shuffle(numbers_48_shuffled)
        
        bets_1_to_8 = []
        for i in range(8):
            bet = sorted(numbers_48_shuffled[i*6:(i+1)*6])
            self.validate_bet(bet, i+1)
            bets_1_to_8.append(bet)
        
        # Validate disjoint property
        all_used = set()
        for bet in bets_1_to_8:
            if all_used & set(bet):
                raise ValueError("Bets 1-8 are not disjoint!")
            all_used.update(bet)
        
        if len(all_used) != 48:
            raise ValueError(f"Bets 1-8 should cover exactly 48 numbers, got {len(all_used)}")
        
        return bets_1_to_8, r
    
    def generate_bet_9(self, r: int, a5: Optional[List[int]] = None) -> Tuple[List[int], Set[int]]:
        """
        Generate bet 9: contains r (the unused number) plus 5 arbitrary numbers (A5).
        
        Args:
            r: The single unused number from bets 1-8
            a5: Optional list of 5 specific numbers to pair with r
            
        Returns:
            Tuple of (bet 9, set A5 of the 5 arbitrary numbers)
        """
        if a5 is None:
            # Randomly select 5 distinct numbers from 1-49 (excluding r)
            available = list(self.all_numbers - {r})
            a5 = random.sample(available, 5)
        else:
            # Validate provided A5
            if len(a5) != 5:
                raise ValueError(f"A5 must contain exactly 5 numbers, got {len(a5)}")
            if len(set(a5)) != 5:
                raise ValueError("A5 numbers must be distinct")
            if not all(1 <= n <= 49 for n in a5):
                raise ValueError("All A5 numbers must be in range 1-49")
            if r in a5:
                raise ValueError(f"A5 cannot contain r={r}")
        
        bet_9 = sorted([r] + a5)
        self.validate_bet(bet_9, 9)
        
        return bet_9, set(a5)
    
    def generate_bets_10_to_16(self, a5: Set[int]) -> Tuple[List[List[int]], Set[int]]:
        """
        Generate bets 10-16: 7 disjoint bets using 42 numbers (excluding A5).
        
        Args:
            a5: Set of 5 numbers that must NOT be used in bets 10-16
            
        Returns:
            Tuple of (list of 7 bets, set of 2 leftover numbers L2)
        """
        # Available numbers: all 49 numbers minus the 5 in A5
        available = list(self.all_numbers - a5)
        
        if len(available) != 44:
            raise ValueError(f"Expected 44 available numbers, got {len(available)}")
        
        # Randomly select 42 numbers from the available 44
        numbers_42 = random.sample(available, 42)
        
        # Partition into 7 bets of 6 numbers each
        random.shuffle(numbers_42)
        bets_10_to_16 = []
        for i in range(7):
            bet = sorted(numbers_42[i*6:(i+1)*6])
            self.validate_bet(bet, 10+i)
            bets_10_to_16.append(bet)
        
        # Validate disjoint property and no A5 overlap
        all_used = set()
        for bet in bets_10_to_16:
            if all_used & set(bet):
                raise ValueError("Bets 10-16 are not disjoint!")
            if set(bet) & a5:
                raise ValueError("Bets 10-16 must not contain any number from A5!")
            all_used.update(bet)
        
        if len(all_used) != 42:
            raise ValueError(f"Bets 10-16 should cover exactly 42 numbers, got {len(all_used)}")
        
        # Find the 2 leftover numbers from the available pool
        l2 = set(available) - all_used
        if len(l2) != 2:
            raise ValueError(f"Expected exactly 2 leftover numbers, got {len(l2)}")
        
        return bets_10_to_16, l2
    
    def generate_bet_17(self, l2: Set[int], extra_4: Optional[List[int]] = None) -> List[int]:
        """
        Generate bet 17: contains the 2 leftover numbers L2 plus 4 other numbers.
        
        Args:
            l2: Set of 2 leftover numbers that must be in bet 17
            extra_4: Optional list of 4 specific numbers to combine with L2
            
        Returns:
            Bet 17 as a sorted list
        """
        l2_list = list(l2)
        
        if extra_4 is None:
            # Randomly select 4 distinct numbers from 1-49 (excluding the 2 in L2)
            available = list(self.all_numbers - l2)
            extra_4 = random.sample(available, 4)
        else:
            # Validate provided extra_4
            if len(extra_4) != 4:
                raise ValueError(f"Extra_4 must contain exactly 4 numbers, got {len(extra_4)}")
            if len(set(extra_4)) != 4:
                raise ValueError("Extra_4 numbers must be distinct")
            if not all(1 <= n <= 49 for n in extra_4):
                raise ValueError("All extra_4 numbers must be in range 1-49")
            if set(extra_4) & l2:
                raise ValueError("Extra_4 cannot contain any number from L2")
        
        bet_17 = sorted(l2_list + extra_4)
        self.validate_bet(bet_17, 17)
        
        return bet_17
    
    def generate_all_bets(self, 
                         numbers_48: Optional[List[int]] = None,
                         a5: Optional[List[int]] = None,
                         extra_4: Optional[List[int]] = None) -> List[List[int]]:
        """
        Generate all 17 bets following the specified construction plan.
        
        Args:
            numbers_48: Optional list of 48 numbers for bets 1-8
            a5: Optional list of 5 numbers to pair with r in bet 9
            extra_4: Optional list of 4 numbers to combine with L2 in bet 17
            
        Returns:
            List of 17 bets
        """
        self.bets = []
        
        # Step 1: Generate bets 1-8 and find unused number r
        print("Generating bets 1-8...")
        bets_1_to_8, r = self.generate_bets_1_to_8(numbers_48)
        self.bets.extend(bets_1_to_8)
        
        # Step 2: Generate bet 9 with r and A5
        print("Generating bet 9...")
        bet_9, a5_set = self.generate_bet_9(r, a5)
        self.bets.append(bet_9)
        
        # Step 3: Generate bets 10-16 (excluding A5) and find L2
        print("Generating bets 10-16...")
        bets_10_to_16, l2 = self.generate_bets_10_to_16(a5_set)
        self.bets.extend(bets_10_to_16)
        
        # Step 4: Generate bet 17 with L2 and 4 extra numbers
        print("Generating bet 17...")
        bet_17 = self.generate_bet_17(l2, extra_4)
        self.bets.append(bet_17)
        
        # Store metadata for summary
        self.r = r
        self.a5_set = a5_set
        self.l2 = l2
        
        return self.bets
    
    def print_summary(self) -> None:
        """Print a detailed summary of the generated bets."""
        print("\n" + "="*70)
        print("17 注聰明組合 (17 Mark 6 Betting Combination)")
        print("="*70)
        
        if self.seed is not None:
            print(f"\nRandom Seed Used: {self.seed}")
        
        print("\n【Bets 1-8】 (第1至第8注)")
        print("-" * 70)
        used_in_1_to_8 = set()
        for i, bet in enumerate(self.bets[:8], 1):
            print(f"Bet {i:2d}: {bet}")
            used_in_1_to_8.update(bet)
        print(f"\nTotal unique numbers used in bets 1-8: {len(used_in_1_to_8)}")
        print(f"Unused number (r): {self.r}")
        
        print("\n【Bet 9】 (第9注)")
        print("-" * 70)
        print(f"Bet  9: {self.bets[8]}")
        print(f"Contains r={self.r} and A5={sorted(self.a5_set)}")
        
        print("\n【Bets 10-16】 (第10至第16注)")
        print("-" * 70)
        used_in_10_to_16 = set()
        for i, bet in enumerate(self.bets[9:16], 10):
            print(f"Bet {i:2d}: {bet}")
            used_in_10_to_16.update(bet)
        print(f"\nTotal unique numbers used in bets 10-16: {len(used_in_10_to_16)}")
        print(f"Leftover numbers (L2): {sorted(self.l2)}")
        print(f"A5 numbers excluded from bets 10-16: {sorted(self.a5_set)}")
        
        print("\n【Bet 17】 (第17注)")
        print("-" * 70)
        print(f"Bet 17: {self.bets[16]}")
        print(f"Contains L2={sorted(self.l2)} plus 4 other numbers")
        
        print("\n" + "="*70)
        print("✓ All 17 bets generated successfully!")
        print("✓ All constraints satisfied!")
        print("="*70)


def main():
    """Main function to demonstrate the bet generator."""
    
    # # Example 1: Fully random generation with seed for reproducibility
    print("\n*** Example 1: Fully Random Generation (with seed=88) ***\n")
    generator1 = Mark6BetGenerator(seed=20260331)
    bets1 = generator1.generate_all_bets()
    generator1.print_summary()
    
    # Example 2: Non-deterministic random generation
    # print("\n\n*** Example 2: Non-Deterministic Random Generation ***\n")
    # generator2 = Mark6BetGenerator(seed=None)
    # bets2 = generator2.generate_all_bets()
    # generator2.print_summary()
    
    # # Example 3: Partially specified generation
    # print("\n\n*** Example 3: Partially Specified Generation ***\n")
    # # Use a seed to generate random A5 for demonstration
    # random.seed(999)
    # random_a5 = sorted(random.sample(range(1, 50), 5))
    # print(f"(Specifying A5 = {random_a5} for bet 9)")
    # generator3 = Mark6BetGenerator(seed=123)
    # bets3 = generator3.generate_all_bets(a5=random_a5)
    # generator3.print_summary()

if __name__ == "__main__":
    main()