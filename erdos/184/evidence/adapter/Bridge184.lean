/-
Bridge from OpenAI's `OAI.ErdosGallai.MainStatement` to the Formal Conjectures
proposition `erdos_184`.

The two definitions below are copied verbatim from Formal Conjectures
(google-deepmind/formal-conjectures, Apache-2.0):
* `SimpleGraph.IsDecomposition` from
  `FormalConjecturesForMathlib/Combinatorics/SimpleGraph/Decomposition.lean`
* `Erdos184.IsCycleOrEdge` from `FormalConjectures/ErdosProblems/184.lean`

The transport between the two statements is ours.
-/
import OAI.Combinatorics.CycleDecomposition.PrefixSelection

namespace SimpleGraph

/-- `D` is a decomposition of `G` into edge-disjoint subgraphs: the edge sets of the members of `D`
are pairwise disjoint and their union is the edge set of `G`. -/
def IsDecomposition {V : Type*} (G : SimpleGraph V) (D : Finset G.Subgraph) : Prop :=
  Set.PairwiseDisjoint (D : Set G.Subgraph) (fun H ↦ H.edgeSet) ∧
  (⋃ H ∈ D, H.edgeSet) = G.edgeSet

end SimpleGraph

namespace Erdos184

open SimpleGraph
open Filter
open scoped Classical

/-- A graph $H$ is a cycle or an edge if it is connected and 2-regular, or if it has exactly one
edge. -/
def IsCycleOrEdge {U : Type*} [Fintype U] (H : SimpleGraph U) : Prop :=
  open scoped Classical in
  (H.Connected ∧ H.IsRegularOfDegree 2) ∨ H.edgeFinset.card = 1

variable {V : Type*} [Fintype V]

/-- A walk whose edge set lies in a subgraph lifts to a walk in the subgraph's coefficient
graph. -/
lemma exists_coe_walk {G : SimpleGraph V} {H : G.Subgraph} {a b : V}
    (q : G.Walk a b) (hq : q.toSubgraph ≤ H) (ha : a ∈ H.verts) (hb : b ∈ H.verts) :
    Nonempty (H.coe.Walk ⟨a, ha⟩ ⟨b, hb⟩) := by
  induction q with
  | nil => exact ⟨.nil⟩
  | cons h q ih =>
      have hle : G.subgraphOfAdj h ⊔ q.toSubgraph ≤ H := hq
      obtain ⟨h1, h2⟩ := sup_le_iff.mp hle
      rw [subgraphOfAdj_le_iff] at h1
      exact ⟨Walk.cons h1.coe (Classical.choice (ih h2 (H.edge_vert h1.symm) ‹_›))⟩

/-- The coefficient graph of the subgraph underlying a cycle walk is connected. -/
lemma toSubgraph_coe_connected {G : SimpleGraph V} {v : V} {p : G.Walk v v} (hp : p.IsCycle) :
    p.toSubgraph.coe.Connected := by
  classical
  rw [connected_iff_exists_forall_reachable]
  refine ⟨⟨v, p.start_mem_verts_toSubgraph⟩, ?_⟩
  rintro ⟨w, hw⟩
  rw [SimpleGraph.Walk.mem_verts_toSubgraph] at hw
  have hle : (p.takeUntil w hw).toSubgraph ≤ p.toSubgraph := by
    have h := congrArg SimpleGraph.Walk.toSubgraph (p.take_spec hw)
    rw [SimpleGraph.Walk.toSubgraph_append] at h
    rw [← h]
    exact le_sup_left
  obtain ⟨q⟩ := exists_coe_walk (p.takeUntil w hw) hle p.start_mem_verts_toSubgraph
    ((p.mem_verts_toSubgraph).mpr hw)
  exact ⟨q⟩

/-- The coefficient graph of the subgraph underlying a cycle walk is 2-regular. -/
lemma toSubgraph_coe_regular {G : SimpleGraph V} {v : V} {p : G.Walk v v} (hp : p.IsCycle) :
    p.toSubgraph.coe.IsRegularOfDegree 2 := by
  classical
  intro x
  have h2 : (p.toSubgraph.neighborSet ↑x).ncard = 2 :=
    hp.ncard_neighborSet_toSubgraph_eq_two ((p.mem_verts_toSubgraph).mp x.2)
  rw [Subgraph.coe_degree, ← h2, Subgraph.degree, ← Nat.card_eq_fintype_card,
    Nat.card_coe_set_eq]

/-- A cycle walk's subgraph satisfies the Formal Conjectures `IsCycleOrEdge`. -/
lemma isCycleOrEdge_toSubgraph_coe {G : SimpleGraph V} {v : V} {p : G.Walk v v}
    (hp : p.IsCycle) : IsCycleOrEdge p.toSubgraph.coe := by
  apply Or.inl
  constructor
  · exact toSubgraph_coe_connected hp
  · intro x
    have h2 : (p.toSubgraph.neighborSet ↑x).ncard = 2 :=
      hp.ncard_neighborSet_toSubgraph_eq_two ((p.mem_verts_toSubgraph).mp x.2)
    rw [Subgraph.coe_degree, ← h2, Subgraph.degree, ← Nat.card_eq_fintype_card,
      Nat.card_coe_set_eq]

/-- The one-edge subgraph satisfies the Formal Conjectures `IsCycleOrEdge`. -/
lemma isCycleOrEdge_subgraphOfAdj_coe {G : SimpleGraph V} {a b : V} (h : G.Adj a b) :
    IsCycleOrEdge (G.subgraphOfAdj h).coe := by
  classical
  right
  have hinj : Function.Injective (Sym2.map (Subtype.val : (G.subgraphOfAdj h).verts → V)) :=
    Sym2.map.injective Subtype.val_injective
  have h2 : (G.subgraphOfAdj h).coe.edgeSet.ncard = (G.subgraphOfAdj h).edgeSet.ncard := by
    rw [← Subgraph.image_coe_edgeSet_coe, Set.ncard_image_of_injective _ hinj]
  show (G.subgraphOfAdj h).coe.edgeSet.toFinset.card = 1
  rw [← Set.ncard_eq_toFinset_card', h2, SimpleGraph.edgeSet_subgraphOfAdj]
  simp

/-- Any subgraph with a single edge has `IsCycleOrEdge` for its coefficient graph. -/
lemma isCycleOrEdge_coe_of_edgeSet_singleton {G : SimpleGraph V} {H : G.Subgraph} {e : Sym2 V}
    (h : H.edgeSet = {e}) : IsCycleOrEdge H.coe := by
  classical
  right
  have hinj : Function.Injective (Sym2.map (Subtype.val : H.verts → V)) :=
    Sym2.map.injective Subtype.val_injective
  have h2 : H.coe.edgeSet.ncard = H.edgeSet.ncard := by
    rw [← Subgraph.image_coe_edgeSet_coe, Set.ncard_image_of_injective _ hinj]
  show H.coe.edgeSet.toFinset.card = 1
  rw [← Set.ncard_eq_toFinset_card', h2, h]
  simp

/-- Every graph on `Fin n` admits a cycle-and-edge decomposition into `k` parts with a uniform
linear bound `k ≤ C * n`; the transport of that statement to the Formal Conjectures
formulation on an arbitrary finite vertex type. -/
theorem erdos_184_of_main (hMain : OAI.ErdosGallai.MainStatement) :
    ∃ f : ℕ → ℝ,
      (f =O[atTop] fun n : ℕ ↦ (n : ℝ)) ∧
      ∀ {V : Type*} [Fintype V] [DecidableEq V] (G : SimpleGraph V),
      ∃ (D : Finset G.Subgraph),
        (∀ H ∈ D, IsCycleOrEdge H.coe) ∧
        IsDecomposition G D ∧
        (D.card : ℝ) ≤ f (Fintype.card V) := by
  obtain ⟨C, hC, hmain⟩ := hMain
  refine ⟨fun n => C * n, ?_, ?_⟩
  · exact (Asymptotics.isBigO_refl (fun n : ℕ => (n : ℝ)) _).const_mul_left C
  · intro V _ _ G
    classical
    let e : V ≃ Fin (Fintype.card V) := Fintype.equivFin V
    let f : G.comap e.symm →g G := SimpleGraph.Hom.comap e.symm G
    have hf : Function.Injective f := fun _ _ hxy => e.symm.injective hxy
    obtain ⟨k, ⟨parts, hparts, hdisj, hunion⟩, hk⟩ := hmain (Fintype.card V) (G.comap e.symm)
    let part : Fin k → Set (Sym2 V) := fun i => Sym2.map f '' parts i
    have hdisj' : Pairwise (fun i j => Disjoint (part i) (part j)) := by
      intro i j hij
      rw [Set.disjoint_left]
      rintro z ⟨a, ha, rfl⟩ ⟨b, hb, hbz⟩
      have hab : a = b := (Sym2.map.injective hf) (by simpa using hbz.symm)
      subst hab
      exact (Set.disjoint_left.mp (hdisj hij)) ha hb
    have hunion' : (⋃ i, part i) = G.edgeSet := by
      have h1 : (⋃ i, Sym2.map f '' parts i) = Sym2.map f '' (⋃ i, parts i) := by
        ext x
        simp only [Set.mem_iUnion, Set.mem_image]
        exact ⟨fun ⟨i, y, hy, hxy⟩ => ⟨y, ⟨i, hy⟩, hxy⟩,
          fun ⟨y, ⟨i, hy⟩, hxy⟩ => ⟨i, y, hy, hxy⟩⟩
      rw [h1, hunion]
      ext x
      constructor
      · rintro ⟨y, hy, rfl⟩
        exact f.map_mem_edgeSet hy
      · intro hx
        revert hx
        induction x using Sym2.ind with
        | h x1 x2 =>
          intro hx
          rw [SimpleGraph.mem_edgeSet] at hx
          exact ⟨s(e x1, e x2), by
            rw [SimpleGraph.mem_edgeSet, SimpleGraph.comap_adj]
            simpa using hx, by simp [f]⟩
    have hex : ∀ i, ∃ H : G.Subgraph, H.edgeSet = part i ∧ IsCycleOrEdge H.coe := by
      intro i
      rcases hparts i with ⟨v, p, hp, hs⟩ | ⟨ed, hed, hs⟩
      · refine ⟨(p.map f).toSubgraph, ?_, isCycleOrEdge_toSubgraph_coe (hp.map hf)⟩
        rw [SimpleGraph.Walk.edgeSet_toSubgraph, SimpleGraph.Walk.edgeSet_map]
        show Sym2.map f '' p.edgeSet = part i
        rw [← hs]
      · have hxy : ∃ x y, (G.comap e.symm).Adj x y ∧ ed = s(x, y) := by
          revert hed
          induction ed using Sym2.ind with
          | h x y =>
            intro hed
            exact ⟨x, y, by simpa using hed, rfl⟩
        obtain ⟨x, y, hxy, rfl⟩ := hxy
        have hAdj : G.Adj (e.symm x) (e.symm y) := by
          simpa [SimpleGraph.comap_adj] using hxy
        refine ⟨G.subgraphOfAdj hAdj, ?_, isCycleOrEdge_subgraphOfAdj_coe hAdj⟩
        rw [SimpleGraph.edgeSet_subgraphOfAdj]
        change {s(e.symm x, e.symm y)} = Sym2.map f '' parts i
        rw [hs]
        simp [f]
    choose H hHedge hHiso using hex
    refine ⟨Finset.univ.image H, ?_, ?_, ?_⟩
    · intro H' hH'
      obtain ⟨i, -, rfl⟩ := Finset.mem_image.mp hH'
      exact hHiso i
    · constructor
      · intro H1 hH1 H2 hH2 hne
        obtain ⟨i, -, rfl⟩ := Finset.mem_image.mp hH1
        obtain ⟨j, -, rfl⟩ := Finset.mem_image.mp hH2
        have hij : i ≠ j := fun h => hne (h ▸ rfl)
        show Disjoint (H i).edgeSet (H j).edgeSet
        rw [hHedge i, hHedge j]
        exact hdisj' hij
      · have hunionD : (⋃ H' ∈ (Finset.univ.image H : Finset G.Subgraph), H'.edgeSet) =
            ⋃ i, part i := by
          ext x
          simp only [Set.mem_iUnion, exists_prop, Finset.mem_image, Finset.mem_univ, true_and]
          constructor
          · rintro ⟨H', hH', hx⟩
            obtain ⟨i, rfl⟩ := hH'
            exact ⟨i, by rwa [← hHedge i]⟩
          · rintro ⟨i, hi⟩
            exact ⟨H i, ⟨i, rfl⟩, by rwa [hHedge i]⟩
        rw [hunionD, hunion']
    · have hcard : (Finset.univ.image H).card ≤ k := by
        calc (Finset.univ.image H).card ≤ (Finset.univ : Finset (Fin k)).card :=
              Finset.card_image_le
          _ = k := by simp
      have : ((Finset.univ.image H).card : ℝ) ≤ (k : ℝ) := by exact_mod_cast hcard
      exact this.trans hk

end Erdos184
