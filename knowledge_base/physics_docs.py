"""
Physics Study Buddy — Knowledge Base
12 B.Tech Physics topics, each 100–500 words, one concept per document.

Kept as a plain Python module so callers can simply `from knowledge_base import DOCUMENTS`.
TOPICS is a convenience list of topic names for UI coverage maps.
"""

DOCUMENTS = [
    {
        "id": "doc_001",
        "topic": "Newton's Laws of Motion",
        "text": (
            "Newton's Laws of Motion form the foundation of classical mechanics. "
            "The First Law (Law of Inertia) states that a body remains at rest or in uniform motion "
            "unless acted upon by an external net force. Inertia is the resistance of an object to any "
            "change in its velocity. The Second Law states that the net force on an object equals the "
            "product of its mass and acceleration: F = ma. This is a vector equation — force and "
            "acceleration share the same direction. The unit of force is Newton (N = kg·m/s²). "
            "The Third Law states that for every action there is an equal and opposite reaction. "
            "Forces always appear in pairs acting on different bodies. "
            "Applications include rocket propulsion, vehicle braking, and projectile motion. "
            "Free Body Diagrams (FBDs) are used to visualise all forces acting on a single body. "
            "Newton's second law in component form: ΣFx = max, ΣFy = may. "
            "Common forces: gravity (mg downward), normal force (perpendicular to surface), "
            "friction (opposing motion), tension (along a string), spring force (F = −kx). "
            "Pseudo-forces arise in non-inertial (accelerating) reference frames."
        ),
    },
    {
        "id": "doc_002",
        "topic": "Work, Energy and Power",
        "text": (
            "Work is defined as W = F · d · cos(θ), where θ is the angle between force and displacement. "
            "Work is a scalar quantity measured in Joules (J). No work is done when force is perpendicular "
            "to displacement (e.g., centripetal force). "
            "Kinetic Energy (KE) is the energy of motion: KE = ½mv². "
            "The Work-Energy Theorem states: Net work done on an object equals the change in its kinetic "
            "energy — W_net = ΔKE = ½mv_f² − ½mv_i². "
            "Potential Energy (PE) is stored energy. Gravitational PE = mgh (near Earth's surface). "
            "Elastic PE stored in a spring = ½kx², where k is the spring constant and x is compression/extension. "
            "Conservation of Mechanical Energy: In the absence of non-conservative forces (like friction), "
            "total mechanical energy E = KE + PE remains constant. "
            "Power is the rate of doing work: P = W/t = F·v. Unit: Watt (W = J/s). "
            "1 horsepower = 746 W. Efficiency = (useful output energy / total input energy) × 100%."
        ),
    },
    {
        "id": "doc_003",
        "topic": "Rotational Motion and Angular Momentum",
        "text": (
            "Rotational motion describes bodies rotating about an axis. "
            "Angular displacement θ is in radians. Angular velocity ω = dθ/dt (rad/s). "
            "Angular acceleration α = dω/dt (rad/s²). "
            "Kinematic equations for constant α mirror linear equations: "
            "ω = ω₀ + αt; θ = ω₀t + ½αt²; ω² = ω₀² + 2αθ. "
            "Torque τ = r × F = rF sin(θ) is the rotational analogue of force. "
            "Moment of Inertia I is the rotational analogue of mass: I = Σmᵢrᵢ² (discrete), "
            "I = ∫r² dm (continuous). "
            "Common I values: solid disk = ½MR²; hollow cylinder = MR²; solid sphere = (2/5)MR²; rod about centre = (1/12)ML². "
            "Parallel Axis Theorem: I = I_cm + Md². "
            "Newton's second law for rotation: τ_net = Iα. "
            "Angular Momentum L = Iω. "
            "Conservation of Angular Momentum: L is conserved when net external torque = 0. "
            "Example: a spinning figure skater pulling arms in (decreasing I) spins faster (ω increases). "
            "Rotational KE = ½Iω². Total KE of rolling body = ½mv² + ½Iω²."
        ),
    },
    {
        "id": "doc_004",
        "topic": "Gravitation and Orbital Mechanics",
        "text": (
            "Newton's Law of Universal Gravitation: every two masses attract each other with force "
            "F = Gm₁m₂/r², where G = 6.674 × 10⁻¹¹ N·m²/kg² is the universal gravitational constant. "
            "Gravitational field g = GM/r². At Earth's surface, g ≈ 9.8 m/s². "
            "Gravitational Potential Energy U = −GMm/r (negative because gravity is attractive). "
            "Escape Velocity: minimum speed to escape a planet's gravity — v_esc = √(2GM/R). "
            "For Earth, v_esc ≈ 11.2 km/s. "
            "Orbital velocity for circular orbit at radius r: v_orb = √(GM/r). "
            "Kepler's Laws: (1) Planets orbit in ellipses with the Sun at one focus. "
            "(2) Equal areas are swept in equal time intervals (conservation of angular momentum). "
            "(3) T² ∝ a³ — the square of the orbital period is proportional to the cube of the semi-major axis. "
            "Geostationary orbit: T = 24 h, orbit at ~35,786 km above equator. "
            "Satellites in lower orbits move faster (smaller r → larger v_orb). "
            "Gravitational binding energy holds planets, stars, and galaxies together."
        ),
    },
    {
        "id": "doc_005",
        "topic": "Thermodynamics — Zeroth, First and Second Laws",
        "text": (
            "Thermodynamics studies heat, work, and energy in systems. "
            "Zeroth Law: If A is in thermal equilibrium with B, and B with C, then A and C are in thermal "
            "equilibrium — this defines temperature. "
            "First Law (Conservation of Energy): ΔU = Q − W, where ΔU is change in internal energy, "
            "Q is heat added to the system, W is work done BY the system. "
            "For an ideal gas: PV = nRT (R = 8.314 J/mol·K). "
            "Processes: Isothermal (T constant, ΔU = 0), Adiabatic (Q = 0, ΔU = −W), "
            "Isochoric (V constant, W = 0), Isobaric (P constant). "
            "Second Law: Heat flows spontaneously from hot to cold. "
            "Entropy S is a measure of disorder; for any natural process, ΔS_universe ≥ 0. "
            "Carnot Efficiency: η = 1 − T_cold/T_hot (maximum efficiency of any heat engine). "
            "Heat engines convert heat to work; refrigerators do the opposite. "
            "Third Law: Entropy of a perfect crystal approaches zero as temperature approaches absolute zero (0 K). "
            "Specific heat capacity c: Q = mcΔT. Latent heat L: Q = mL (for phase changes)."
        ),
    },
    {
        "id": "doc_006",
        "topic": "Electrostatics and Coulomb's Law",
        "text": (
            "Electrostatics studies charges at rest. "
            "Coulomb's Law: Force between two point charges — F = kq₁q₂/r², "
            "where k = 9 × 10⁹ N·m²/C² (= 1/4πε₀, ε₀ = 8.85 × 10⁻¹² C²/N·m²). "
            "Like charges repel; opposite charges attract. "
            "Electric Field E = F/q₀ = kQ/r² (due to point charge Q). Units: N/C or V/m. "
            "Electric field lines go from positive to negative charges and never cross. "
            "Gauss's Law: ∮E·dA = Q_enclosed/ε₀ — useful for symmetric charge distributions. "
            "Electric Potential V = kQ/r (scalar). Potential difference ΔV = W/q. "
            "Relation: E = −dV/dr (field is negative gradient of potential). "
            "Capacitance C = Q/V. For a parallel plate capacitor: C = ε₀A/d. "
            "Energy stored in capacitor: U = ½CV² = Q²/2C. "
            "Dielectric materials increase capacitance by factor κ (dielectric constant): C = κε₀A/d. "
            "Conductors in electrostatic equilibrium have E = 0 inside; charges reside on the surface."
        ),
    },
    {
        "id": "doc_007",
        "topic": "Electromagnetic Induction and Faraday's Law",
        "text": (
            "Electromagnetic induction is the production of EMF by changing magnetic flux. "
            "Magnetic Flux Φ = B·A·cos(θ), where B is magnetic field strength and A is area. Unit: Weber (Wb). "
            "Faraday's Law: induced EMF ε = −dΦ/dt (the minus sign comes from Lenz's Law). "
            "Lenz's Law: the induced current opposes the change that caused it. "
            "Motional EMF: ε = BLv, where L is conductor length and v is its velocity. "
            "Self-Inductance L (henry, H): ε = −L dI/dt. "
            "Energy stored in an inductor: U = ½LI². "
            "Mutual Inductance M: EMF induced in coil 2 due to changing current in coil 1. "
            "Transformers work on mutual induction: V₁/V₂ = N₁/N₂ = I₂/I₁ (ideal transformer). "
            "AC Generator: rotating coil in magnetic field produces sinusoidal EMF: ε = NBAω sin(ωt). "
            "Eddy currents are induced in bulk conductors; they cause heating (used in induction cooktops) "
            "and are reduced by laminating cores. "
            "Maxwell's equations unify electricity, magnetism, and optics."
        ),
    },
    {
        "id": "doc_008",
        "topic": "Wave Optics — Interference and Diffraction",
        "text": (
            "Wave optics treats light as a wave (wavelength λ, frequency f, speed c = fλ). "
            "Interference occurs when two coherent waves superpose. "
            "Young's Double Slit Experiment: two slits separated by d, screen at distance D. "
            "Constructive interference (bright fringe): d sin θ = mλ (m = 0, ±1, ±2, …). "
            "Fringe width β = λD/d. "
            "Destructive interference (dark fringe): d sin θ = (m + ½)λ. "
            "Thin Film Interference: light reflected from front and back surfaces of a thin film "
            "interferes. Condition depends on refractive index and film thickness. "
            "Diffraction: bending of waves around obstacles or through slits. "
            "Single slit diffraction: first minimum at sin θ = λ/a, where a is slit width. "
            "Diffraction grating: d sin θ = mλ, gives sharp bright lines, used in spectroscopy. "
            "Brewster's Angle: angle of incidence at which reflected light is fully polarised: "
            "tan θ_B = n₂/n₁. "
            "Huygens' Principle: every point on a wavefront is a source of secondary spherical wavelets. "
            "Resolving Power of optical instruments is limited by diffraction (Rayleigh criterion: "
            "θ_min = 1.22 λ/D)."
        ),
    },
    {
        "id": "doc_009",
        "topic": "Modern Physics and Photoelectric Effect",
        "text": (
            "Modern physics covers quantum mechanics and special relativity. "
            "Photoelectric Effect: light ejects electrons from a metal surface when its frequency "
            "exceeds a threshold f₀. "
            "Einstein's equation: KE_max = hf − φ, where h = 6.626 × 10⁻³⁴ J·s (Planck's constant) "
            "and φ = hf₀ is the work function of the metal. "
            "Photon energy E = hf = hc/λ. Photon momentum p = h/λ. "
            "de Broglie Wavelength: every particle has an associated wavelength λ = h/(mv). "
            "Bohr Model of Hydrogen: electrons occupy discrete orbits. "
            "Energy of nth level: Eₙ = −13.6/n² eV. "
            "Photon emitted/absorbed when electron transitions: ΔE = hf. "
            "Heisenberg Uncertainty Principle: Δx·Δp ≥ ℏ/2, ΔE·Δt ≥ ℏ/2. "
            "Wave-particle duality: light and matter exhibit both wave and particle properties. "
            "Special Relativity (Einstein, 1905): "
            "(1) Laws of physics are the same in all inertial frames. "
            "(2) Speed of light c is constant in all inertial frames. "
            "Time dilation: Δt = γΔt₀. Length contraction: L = L₀/γ. "
            "Mass-energy equivalence: E = mc²."
        ),
    },
    {
        "id": "doc_010",
        "topic": "Simple Harmonic Motion",
        "text": (
            "Simple Harmonic Motion (SHM) is periodic oscillation where restoring force is proportional "
            "to displacement: F = −kx (Hooke's Law for springs). "
            "Equation of motion: d²x/dt² = −ω²x, where ω = √(k/m) is angular frequency (rad/s). "
            "General solution: x(t) = A cos(ωt + φ), where A is amplitude and φ is initial phase. "
            "Velocity: v(t) = −Aω sin(ωt + φ). At any position: v = ω√(A² − x²). "
            "Acceleration: a(t) = −Aω² cos(ωt + φ) = −ω²x. "
            "Period T = 2π/ω = 2π√(m/k). Frequency f = 1/T. "
            "Energy in SHM: KE = ½mv², PE = ½kx², Total E = ½kA² = constant. "
            "Simple Pendulum: T = 2π√(L/g) for small angles (< 15°). "
            "Physical Pendulum: T = 2π√(I/mgd), where d is distance from pivot to centre of mass. "
            "Resonance: amplitude is maximum when driving frequency equals natural frequency. "
            "Damped SHM: amplitude decays exponentially; over-damped, critically-damped, under-damped. "
            "SHM examples: spring-mass system, LC circuit, molecular vibrations, seismic oscillations."
        ),
    },
    {
        "id": "doc_011",
        "topic": "Fluid Mechanics and Bernoulli's Theorem",
        "text": (
            "Fluid mechanics covers liquids and gases in rest and motion. "
            "Pressure P = F/A. In a fluid at depth h: P = P₀ + ρgh (Pascal's Law). "
            "Buoyancy (Archimedes' Principle): upward buoyant force = weight of fluid displaced = ρ_fluid · V · g. "
            "Continuity Equation: A₁v₁ = A₂v₂ (conservation of mass for incompressible flow). "
            "Bernoulli's Theorem (conservation of energy for ideal fluid flow): "
            "P + ½ρv² + ρgh = constant along a streamline. "
            "Consequences: higher speed → lower pressure (explains lift on aircraft wings, Venturi meter). "
            "Torricelli's Theorem: speed of fluid draining from a hole at depth h below surface: "
            "v = √(2gh). "
            "Viscosity: internal friction in fluids. Newtonian fluids obey τ = η(dv/dy). "
            "Stokes' Law: drag force on a sphere: F = 6πηrv. Terminal velocity reached when drag = weight. "
            "Reynolds Number Re = ρvL/η distinguishes laminar (Re < 2000) from turbulent (Re > 4000) flow. "
            "Surface Tension: cohesive force at liquid surface. Capillary rise: h = 2T cos θ/(ρgr)."
        ),
    },
    {
        "id": "doc_012",
        "topic": "Current Electricity and Ohm's Law",
        "text": (
            "Current I = dQ/dt is the rate of flow of charge. Unit: Ampere (A). "
            "Ohm's Law: V = IR, where R is resistance (Ohm, Ω). "
            "Resistivity: R = ρL/A, where ρ is resistivity of the material, L is length, A is cross-section. "
            "Resistivity increases with temperature for metals: ρ = ρ₀(1 + αΔT). "
            "Series circuits: R_total = R₁ + R₂ + …; same current through all. "
            "Parallel circuits: 1/R_total = 1/R₁ + 1/R₂ + …; same voltage across all. "
            "Kirchhoff's Laws: (1) KCL — sum of currents at a junction = 0 (charge conservation). "
            "(2) KVL — sum of potential differences around a closed loop = 0 (energy conservation). "
            "Power dissipated: P = IV = I²R = V²/R. Unit: Watt (W). "
            "EMF (ε) and internal resistance (r): terminal voltage V = ε − Ir. "
            "Wheatstone Bridge: used to measure unknown resistance; balanced when R₁/R₂ = R₃/R₄. "
            "Capacitors in circuits: charge/discharge follows Q = Q₀(1 − e^(−t/RC)) or Q = Q₀e^(−t/RC). "
            "Time constant τ = RC. "
            "Electric energy consumed: E = Pt = VIt. Billing unit: 1 kWh = 3.6 × 10⁶ J."
        ),
    },
]

# Convenience — ordered list of topic names for UI coverage maps etc.
TOPICS = [doc["topic"] for doc in DOCUMENTS]
