class_name Target
extends RefCounted
## One thing on the road that the squad can shoot or run into.
## kind: walker, runner, brute, spitter, bloater, gate, barrier, cage, boss.

var kind: String = ""
var is_zombie: bool = false
var alive: bool = true
var solid: bool = true  # bullets hit it
var x: float = 0.0
var z: float = 0.0
var hw: float = 0.3  # half width
var hd: float = 0.3  # half depth
var hp: float = 1.0
var max_hp: float = 1.0
var age: float = 0.0

# zombies
var spd: float = 0.0
var dmg: int = 1
var base_x: float = 0.0
var cd: float = 0.0
var quiet: bool = false  # dies without its death effect (airstrike)

# gates
var op: String = "add"  # add, mul, dmg (tenths), rate (percent), pierce, shield
var cost: int = 0  # soldiers given up to take this gate
var v: int = 0
var shoot: bool = false
var hits: float = 0.0
var pair: int = 0
var passed: bool = false  # went by without being taken: it scrolls on past the squad

# cages
var power: String = ""
var free: bool = false

# boss
var boss_kind: String = ""
var trickle: float = 0.0
var phase: int = 1  # 2 from half health: the boss changes how it fights
var state: String = ""  # "" fighting, "rage" (roaring into phase 2), "burrow" (under the road)
var state_t: float = 0.0  # time left in the state
var hop_t: float = 0.0  # time until the boss moves to another lane
var burrow_t: float = 0.0  # Brood Mother, phase 2: time until she next burrows
var attack_n: int = 0  # attacks made, to take turns between kinds of attack
