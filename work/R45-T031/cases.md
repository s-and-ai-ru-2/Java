# Hopcroft-Karp Regression Test Evidence

## 1. Smallest valid input — zero-sized graph
Source: HopcroftKarp.java lines 29, 33–38 and 42–51.

Input:
- nLeft = 0
- nRight = 0
- adj = []

Expected:
- maxMatching() = 0
- left matches = []
- right matches = []

Actual:
- maxMatching() = 0
- left matches = []
- right matches = []
- All assertions passed.

## 2. Ordinary input — single edge
Source: HopcroftKarp.java lines 29–31, 42–51 and 96–101.

Input:
- nLeft = 1
- nRight = 1
- adj = [[0]]

Expected:
- maxMatching() = 1
- left matches = [0]
- right matches = [0]

Actual:
- maxMatching() = 1
- left matches = [0]
- right matches = [0]
- All assertions passed.

## 3. Repeated-edge boundary
Source: HopcroftKarp.java lines 69–70 and 84–88.

Input:
- nLeft = 1
- nRight = 1
- adj = [[0, 0]]

Expected:
- maxMatching() = 1
- left matches = [0]
- right matches = [0]

Actual:
- maxMatching() = 1
- left matches = [0]
- right matches = [0]
- All assertions passed.

## 4. Defensive-copy mutation check
Source: HopcroftKarp.java lines 96–101.

Input:
- nLeft = 1
- nRight = 1
- adj = [[0]]

Operation:
- Calculate the maximum matching.
- Change the returned left and right arrays to [-1].
- Retrieve both arrays again.

Expected:
- Fresh left matches = [0]
- Fresh right matches = [0]

Actual:
- maxMatching() = 1
- left matches after modifying returned copy = [0]
- right matches after modifying returned copy = [0]
- All assertions passed.
