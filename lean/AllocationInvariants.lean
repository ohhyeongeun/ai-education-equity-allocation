/-!
# AllocationInvariants.lean

Pure Lean 4 (no Mathlib, zero `sorry`, zero custom `axiom`) formalizing
internal algebraic invariants of discrete, non-negative educational resource
allocation under budget and minimum-floor constraints.

Scope disclaimer:
These theorems establish **internal logical consistency** of the allocation
operators over natural numbers (representing scaled indivisible resource units).
They do NOT certify external empirical validity, causal learning gains, or
political feasibility in any specific national education system.

Author: Hyeon-Geun Oh (오현근 / 吳賢根)
Affiliation: Department of Land Management, College of Humanities and Social Sciences, Cheongju University
ORCID: https://orcid.org/0009-0007-6327-2520
License: MIT
-/

namespace AllocationInvariants

/-- Total allocated units across a finite list of groups. -/
def totalAlloc : List Nat → Nat
  | [] => 0
  | x :: xs => x + totalAlloc xs

/-- Element-wise sum of two equal-length allocation vectors (floor + residual). -/
def addVec : List Nat → List Nat → List Nat
  | [], _ => []
  | _, [] => []
  | f :: fs, r :: rs => (f + r) :: addVec fs rs

/-- Pointwise dominance relation: every group receives at least the specified floor. -/
def Dominates : List Nat → List Nat → Prop
  | [], [] => True
  | a :: as, b :: bs => a ≥ b ∧ Dominates as bs
  | _, _ => False

/-- Theorem 1 (Budget Additivity): Total allocation of (floor + residual) equals
    the sum of total floor and total residual allocations. -/
theorem totalAlloc_addVec (floors residuals : List Nat) (h : floors.length = residuals.length) :
    totalAlloc (addVec floors residuals) = totalAlloc floors + totalAlloc residuals := by
  induction floors generalizing residuals with
  | nil =>
      cases residuals with
      | nil => simp [addVec, totalAlloc]
      | cons _ _ => cases h
  | cons f fs ih =>
      cases residuals with
      | nil => cases h
      | cons r rs =>
          simp only [List.length_cons, Nat.succ.injEq] at h
          simp [addVec, totalAlloc, ih rs h]
          omega

/-- Theorem 2 (Budget Conservation): If floor cost plus residual cost is within
    budget `B`, the hybrid (floor + residual) allocation respects budget `B`. -/
theorem hybrid_budget_conservation
    (floors residuals : List Nat) (budget : Nat)
    (hlen : floors.length = residuals.length)
    (hbound : totalAlloc floors + totalAlloc residuals ≤ budget) :
    totalAlloc (addVec floors residuals) ≤ budget := by
  rw [totalAlloc_addVec floors residuals hlen]
  exact hbound

/-- Theorem 3 (Floor Guarantee): Adding any non-negative residual vector preserves
    the guaranteed minimum floor for every student group. -/
theorem hybrid_dominates_floor
    (floors residuals : List Nat)
    (hlen : floors.length = residuals.length) :
    Dominates (addVec floors residuals) floors := by
  induction floors generalizing residuals with
  | nil =>
      cases residuals with
      | nil => simp [addVec, Dominates]
      | cons _ _ => cases hlen
  | cons f fs ih =>
      cases residuals with
      | nil => cases hlen
      | cons r rs =>
          simp only [List.length_cons, Nat.succ.injEq] at hlen
          refine ⟨?_, ih rs hlen⟩
          omega

/-- Theorem 4 (Monotonicity of Total Welfare): Adding non-negative units to any
    group strictly preserves or increases total allocated resources. -/
theorem totalAlloc_mono_add (base extra : List Nat) (hlen : base.length = extra.length) :
    totalAlloc base ≤ totalAlloc (addVec base extra) := by
  rw [totalAlloc_addVec base extra hlen]
  omega

/-- Theorem 5 (Rawlsian Transfer Invariant on a 2-group Pair):
    Transferring 1 unit from a richer group (`hi`) to a poorer group (`lo`)
    when `lo < hi` preserves the total budget and strictly improves or preserves
    the worst-off (minimum) group's allocation. -/
theorem transfer_preserves_sum_and_improves_min (lo hi : Nat) (h : lo < hi) :
    (lo + 1) + (hi - 1) = lo + hi ∧ Nat.min lo hi ≤ Nat.min (lo + 1) (hi - 1) := by
  constructor
  · omega
  · simp only [Nat.min_def]
    split <;> split <;> omega

/-- Theorem 6 (Exact Split Feasibility): Given floor `m` and total budget `B` with
    `m ≤ B`, there exists a residual `r` such that `m + r = B`. -/
theorem residual_exists (m B : Nat) (h : m ≤ B) : ∃ r : Nat, m + r = B := by
  exact ⟨B - m, by omega⟩

end AllocationInvariants
