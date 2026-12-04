scoreboard players set #owned0 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk0 isle_job run forceload query ^-128 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk0 isle_job matches 0 store success score #owned0 isle_job run forceload add ^-128 ^-128
execute if score #chunk0 isle_job matches 0 unless score #owned0 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned1 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk1 isle_job run forceload query ^-128 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk1 isle_job matches 0 store success score #owned1 isle_job run forceload add ^-128 ^-112
execute if score #chunk1 isle_job matches 0 unless score #owned1 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned2 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk2 isle_job run forceload query ^-128 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk2 isle_job matches 0 store success score #owned2 isle_job run forceload add ^-128 ^-96
execute if score #chunk2 isle_job matches 0 unless score #owned2 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned3 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk3 isle_job run forceload query ^-128 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk3 isle_job matches 0 store success score #owned3 isle_job run forceload add ^-128 ^-80
execute if score #chunk3 isle_job matches 0 unless score #owned3 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned4 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk4 isle_job run forceload query ^-128 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk4 isle_job matches 0 store success score #owned4 isle_job run forceload add ^-128 ^-64
execute if score #chunk4 isle_job matches 0 unless score #owned4 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned5 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk5 isle_job run forceload query ^-128 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk5 isle_job matches 0 store success score #owned5 isle_job run forceload add ^-128 ^-48
execute if score #chunk5 isle_job matches 0 unless score #owned5 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned6 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk6 isle_job run forceload query ^-128 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk6 isle_job matches 0 store success score #owned6 isle_job run forceload add ^-128 ^-32
execute if score #chunk6 isle_job matches 0 unless score #owned6 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned7 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk7 isle_job run forceload query ^-128 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk7 isle_job matches 0 store success score #owned7 isle_job run forceload add ^-128 ^-16
execute if score #chunk7 isle_job matches 0 unless score #owned7 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned8 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk8 isle_job run forceload query ^-128 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk8 isle_job matches 0 store success score #owned8 isle_job run forceload add ^-128 ^0
execute if score #chunk8 isle_job matches 0 unless score #owned8 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned9 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk9 isle_job run forceload query ^-128 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk9 isle_job matches 0 store success score #owned9 isle_job run forceload add ^-128 ^16
execute if score #chunk9 isle_job matches 0 unless score #owned9 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned10 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk10 isle_job run forceload query ^-128 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk10 isle_job matches 0 store success score #owned10 isle_job run forceload add ^-128 ^32
execute if score #chunk10 isle_job matches 0 unless score #owned10 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned11 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk11 isle_job run forceload query ^-128 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk11 isle_job matches 0 store success score #owned11 isle_job run forceload add ^-128 ^48
execute if score #chunk11 isle_job matches 0 unless score #owned11 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned12 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk12 isle_job run forceload query ^-128 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk12 isle_job matches 0 store success score #owned12 isle_job run forceload add ^-128 ^64
execute if score #chunk12 isle_job matches 0 unless score #owned12 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned13 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk13 isle_job run forceload query ^-128 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk13 isle_job matches 0 store success score #owned13 isle_job run forceload add ^-128 ^80
execute if score #chunk13 isle_job matches 0 unless score #owned13 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned14 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk14 isle_job run forceload query ^-128 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk14 isle_job matches 0 store success score #owned14 isle_job run forceload add ^-128 ^96
execute if score #chunk14 isle_job matches 0 unless score #owned14 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned15 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk15 isle_job run forceload query ^-128 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk15 isle_job matches 0 store success score #owned15 isle_job run forceload add ^-128 ^112
execute if score #chunk15 isle_job matches 0 unless score #owned15 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned16 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk16 isle_job run forceload query ^-112 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk16 isle_job matches 0 store success score #owned16 isle_job run forceload add ^-112 ^-128
execute if score #chunk16 isle_job matches 0 unless score #owned16 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned17 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk17 isle_job run forceload query ^-112 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk17 isle_job matches 0 store success score #owned17 isle_job run forceload add ^-112 ^-112
execute if score #chunk17 isle_job matches 0 unless score #owned17 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned18 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk18 isle_job run forceload query ^-112 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk18 isle_job matches 0 store success score #owned18 isle_job run forceload add ^-112 ^-96
execute if score #chunk18 isle_job matches 0 unless score #owned18 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned19 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk19 isle_job run forceload query ^-112 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk19 isle_job matches 0 store success score #owned19 isle_job run forceload add ^-112 ^-80
execute if score #chunk19 isle_job matches 0 unless score #owned19 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned20 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk20 isle_job run forceload query ^-112 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk20 isle_job matches 0 store success score #owned20 isle_job run forceload add ^-112 ^-64
execute if score #chunk20 isle_job matches 0 unless score #owned20 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned21 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk21 isle_job run forceload query ^-112 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk21 isle_job matches 0 store success score #owned21 isle_job run forceload add ^-112 ^-48
execute if score #chunk21 isle_job matches 0 unless score #owned21 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned22 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk22 isle_job run forceload query ^-112 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk22 isle_job matches 0 store success score #owned22 isle_job run forceload add ^-112 ^-32
execute if score #chunk22 isle_job matches 0 unless score #owned22 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned23 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk23 isle_job run forceload query ^-112 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk23 isle_job matches 0 store success score #owned23 isle_job run forceload add ^-112 ^-16
execute if score #chunk23 isle_job matches 0 unless score #owned23 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned24 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk24 isle_job run forceload query ^-112 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk24 isle_job matches 0 store success score #owned24 isle_job run forceload add ^-112 ^0
execute if score #chunk24 isle_job matches 0 unless score #owned24 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned25 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk25 isle_job run forceload query ^-112 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk25 isle_job matches 0 store success score #owned25 isle_job run forceload add ^-112 ^16
execute if score #chunk25 isle_job matches 0 unless score #owned25 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned26 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk26 isle_job run forceload query ^-112 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk26 isle_job matches 0 store success score #owned26 isle_job run forceload add ^-112 ^32
execute if score #chunk26 isle_job matches 0 unless score #owned26 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned27 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk27 isle_job run forceload query ^-112 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk27 isle_job matches 0 store success score #owned27 isle_job run forceload add ^-112 ^48
execute if score #chunk27 isle_job matches 0 unless score #owned27 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned28 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk28 isle_job run forceload query ^-112 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk28 isle_job matches 0 store success score #owned28 isle_job run forceload add ^-112 ^64
execute if score #chunk28 isle_job matches 0 unless score #owned28 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned29 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk29 isle_job run forceload query ^-112 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk29 isle_job matches 0 store success score #owned29 isle_job run forceload add ^-112 ^80
execute if score #chunk29 isle_job matches 0 unless score #owned29 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned30 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk30 isle_job run forceload query ^-112 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk30 isle_job matches 0 store success score #owned30 isle_job run forceload add ^-112 ^96
execute if score #chunk30 isle_job matches 0 unless score #owned30 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned31 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk31 isle_job run forceload query ^-112 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk31 isle_job matches 0 store success score #owned31 isle_job run forceload add ^-112 ^112
execute if score #chunk31 isle_job matches 0 unless score #owned31 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned32 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk32 isle_job run forceload query ^-96 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk32 isle_job matches 0 store success score #owned32 isle_job run forceload add ^-96 ^-128
execute if score #chunk32 isle_job matches 0 unless score #owned32 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned33 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk33 isle_job run forceload query ^-96 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk33 isle_job matches 0 store success score #owned33 isle_job run forceload add ^-96 ^-112
execute if score #chunk33 isle_job matches 0 unless score #owned33 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned34 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk34 isle_job run forceload query ^-96 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk34 isle_job matches 0 store success score #owned34 isle_job run forceload add ^-96 ^-96
execute if score #chunk34 isle_job matches 0 unless score #owned34 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned35 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk35 isle_job run forceload query ^-96 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk35 isle_job matches 0 store success score #owned35 isle_job run forceload add ^-96 ^-80
execute if score #chunk35 isle_job matches 0 unless score #owned35 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned36 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk36 isle_job run forceload query ^-96 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk36 isle_job matches 0 store success score #owned36 isle_job run forceload add ^-96 ^-64
execute if score #chunk36 isle_job matches 0 unless score #owned36 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned37 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk37 isle_job run forceload query ^-96 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk37 isle_job matches 0 store success score #owned37 isle_job run forceload add ^-96 ^-48
execute if score #chunk37 isle_job matches 0 unless score #owned37 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned38 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk38 isle_job run forceload query ^-96 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk38 isle_job matches 0 store success score #owned38 isle_job run forceload add ^-96 ^-32
execute if score #chunk38 isle_job matches 0 unless score #owned38 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned39 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk39 isle_job run forceload query ^-96 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk39 isle_job matches 0 store success score #owned39 isle_job run forceload add ^-96 ^-16
execute if score #chunk39 isle_job matches 0 unless score #owned39 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned40 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk40 isle_job run forceload query ^-96 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk40 isle_job matches 0 store success score #owned40 isle_job run forceload add ^-96 ^0
execute if score #chunk40 isle_job matches 0 unless score #owned40 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned41 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk41 isle_job run forceload query ^-96 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk41 isle_job matches 0 store success score #owned41 isle_job run forceload add ^-96 ^16
execute if score #chunk41 isle_job matches 0 unless score #owned41 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned42 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk42 isle_job run forceload query ^-96 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk42 isle_job matches 0 store success score #owned42 isle_job run forceload add ^-96 ^32
execute if score #chunk42 isle_job matches 0 unless score #owned42 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned43 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk43 isle_job run forceload query ^-96 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk43 isle_job matches 0 store success score #owned43 isle_job run forceload add ^-96 ^48
execute if score #chunk43 isle_job matches 0 unless score #owned43 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned44 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk44 isle_job run forceload query ^-96 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk44 isle_job matches 0 store success score #owned44 isle_job run forceload add ^-96 ^64
execute if score #chunk44 isle_job matches 0 unless score #owned44 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned45 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk45 isle_job run forceload query ^-96 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk45 isle_job matches 0 store success score #owned45 isle_job run forceload add ^-96 ^80
execute if score #chunk45 isle_job matches 0 unless score #owned45 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned46 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk46 isle_job run forceload query ^-96 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk46 isle_job matches 0 store success score #owned46 isle_job run forceload add ^-96 ^96
execute if score #chunk46 isle_job matches 0 unless score #owned46 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned47 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk47 isle_job run forceload query ^-96 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk47 isle_job matches 0 store success score #owned47 isle_job run forceload add ^-96 ^112
execute if score #chunk47 isle_job matches 0 unless score #owned47 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned48 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk48 isle_job run forceload query ^-80 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk48 isle_job matches 0 store success score #owned48 isle_job run forceload add ^-80 ^-128
execute if score #chunk48 isle_job matches 0 unless score #owned48 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned49 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk49 isle_job run forceload query ^-80 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk49 isle_job matches 0 store success score #owned49 isle_job run forceload add ^-80 ^-112
execute if score #chunk49 isle_job matches 0 unless score #owned49 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned50 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk50 isle_job run forceload query ^-80 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk50 isle_job matches 0 store success score #owned50 isle_job run forceload add ^-80 ^-96
execute if score #chunk50 isle_job matches 0 unless score #owned50 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned51 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk51 isle_job run forceload query ^-80 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk51 isle_job matches 0 store success score #owned51 isle_job run forceload add ^-80 ^-80
execute if score #chunk51 isle_job matches 0 unless score #owned51 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned52 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk52 isle_job run forceload query ^-80 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk52 isle_job matches 0 store success score #owned52 isle_job run forceload add ^-80 ^-64
execute if score #chunk52 isle_job matches 0 unless score #owned52 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned53 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk53 isle_job run forceload query ^-80 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk53 isle_job matches 0 store success score #owned53 isle_job run forceload add ^-80 ^-48
execute if score #chunk53 isle_job matches 0 unless score #owned53 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned54 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk54 isle_job run forceload query ^-80 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk54 isle_job matches 0 store success score #owned54 isle_job run forceload add ^-80 ^-32
execute if score #chunk54 isle_job matches 0 unless score #owned54 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned55 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk55 isle_job run forceload query ^-80 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk55 isle_job matches 0 store success score #owned55 isle_job run forceload add ^-80 ^-16
execute if score #chunk55 isle_job matches 0 unless score #owned55 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned56 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk56 isle_job run forceload query ^-80 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk56 isle_job matches 0 store success score #owned56 isle_job run forceload add ^-80 ^0
execute if score #chunk56 isle_job matches 0 unless score #owned56 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned57 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk57 isle_job run forceload query ^-80 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk57 isle_job matches 0 store success score #owned57 isle_job run forceload add ^-80 ^16
execute if score #chunk57 isle_job matches 0 unless score #owned57 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned58 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk58 isle_job run forceload query ^-80 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk58 isle_job matches 0 store success score #owned58 isle_job run forceload add ^-80 ^32
execute if score #chunk58 isle_job matches 0 unless score #owned58 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned59 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk59 isle_job run forceload query ^-80 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk59 isle_job matches 0 store success score #owned59 isle_job run forceload add ^-80 ^48
execute if score #chunk59 isle_job matches 0 unless score #owned59 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned60 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk60 isle_job run forceload query ^-80 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk60 isle_job matches 0 store success score #owned60 isle_job run forceload add ^-80 ^64
execute if score #chunk60 isle_job matches 0 unless score #owned60 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned61 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk61 isle_job run forceload query ^-80 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk61 isle_job matches 0 store success score #owned61 isle_job run forceload add ^-80 ^80
execute if score #chunk61 isle_job matches 0 unless score #owned61 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned62 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk62 isle_job run forceload query ^-80 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk62 isle_job matches 0 store success score #owned62 isle_job run forceload add ^-80 ^96
execute if score #chunk62 isle_job matches 0 unless score #owned62 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned63 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk63 isle_job run forceload query ^-80 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk63 isle_job matches 0 store success score #owned63 isle_job run forceload add ^-80 ^112
execute if score #chunk63 isle_job matches 0 unless score #owned63 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned64 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk64 isle_job run forceload query ^-64 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk64 isle_job matches 0 store success score #owned64 isle_job run forceload add ^-64 ^-128
execute if score #chunk64 isle_job matches 0 unless score #owned64 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned65 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk65 isle_job run forceload query ^-64 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk65 isle_job matches 0 store success score #owned65 isle_job run forceload add ^-64 ^-112
execute if score #chunk65 isle_job matches 0 unless score #owned65 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned66 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk66 isle_job run forceload query ^-64 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk66 isle_job matches 0 store success score #owned66 isle_job run forceload add ^-64 ^-96
execute if score #chunk66 isle_job matches 0 unless score #owned66 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned67 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk67 isle_job run forceload query ^-64 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk67 isle_job matches 0 store success score #owned67 isle_job run forceload add ^-64 ^-80
execute if score #chunk67 isle_job matches 0 unless score #owned67 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned68 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk68 isle_job run forceload query ^-64 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk68 isle_job matches 0 store success score #owned68 isle_job run forceload add ^-64 ^-64
execute if score #chunk68 isle_job matches 0 unless score #owned68 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned69 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk69 isle_job run forceload query ^-64 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk69 isle_job matches 0 store success score #owned69 isle_job run forceload add ^-64 ^-48
execute if score #chunk69 isle_job matches 0 unless score #owned69 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned70 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk70 isle_job run forceload query ^-64 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk70 isle_job matches 0 store success score #owned70 isle_job run forceload add ^-64 ^-32
execute if score #chunk70 isle_job matches 0 unless score #owned70 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned71 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk71 isle_job run forceload query ^-64 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk71 isle_job matches 0 store success score #owned71 isle_job run forceload add ^-64 ^-16
execute if score #chunk71 isle_job matches 0 unless score #owned71 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned72 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk72 isle_job run forceload query ^-64 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk72 isle_job matches 0 store success score #owned72 isle_job run forceload add ^-64 ^0
execute if score #chunk72 isle_job matches 0 unless score #owned72 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned73 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk73 isle_job run forceload query ^-64 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk73 isle_job matches 0 store success score #owned73 isle_job run forceload add ^-64 ^16
execute if score #chunk73 isle_job matches 0 unless score #owned73 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned74 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk74 isle_job run forceload query ^-64 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk74 isle_job matches 0 store success score #owned74 isle_job run forceload add ^-64 ^32
execute if score #chunk74 isle_job matches 0 unless score #owned74 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned75 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk75 isle_job run forceload query ^-64 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk75 isle_job matches 0 store success score #owned75 isle_job run forceload add ^-64 ^48
execute if score #chunk75 isle_job matches 0 unless score #owned75 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned76 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk76 isle_job run forceload query ^-64 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk76 isle_job matches 0 store success score #owned76 isle_job run forceload add ^-64 ^64
execute if score #chunk76 isle_job matches 0 unless score #owned76 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned77 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk77 isle_job run forceload query ^-64 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk77 isle_job matches 0 store success score #owned77 isle_job run forceload add ^-64 ^80
execute if score #chunk77 isle_job matches 0 unless score #owned77 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned78 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk78 isle_job run forceload query ^-64 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk78 isle_job matches 0 store success score #owned78 isle_job run forceload add ^-64 ^96
execute if score #chunk78 isle_job matches 0 unless score #owned78 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned79 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk79 isle_job run forceload query ^-64 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk79 isle_job matches 0 store success score #owned79 isle_job run forceload add ^-64 ^112
execute if score #chunk79 isle_job matches 0 unless score #owned79 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned80 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk80 isle_job run forceload query ^-48 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk80 isle_job matches 0 store success score #owned80 isle_job run forceload add ^-48 ^-128
execute if score #chunk80 isle_job matches 0 unless score #owned80 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned81 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk81 isle_job run forceload query ^-48 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk81 isle_job matches 0 store success score #owned81 isle_job run forceload add ^-48 ^-112
execute if score #chunk81 isle_job matches 0 unless score #owned81 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned82 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk82 isle_job run forceload query ^-48 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk82 isle_job matches 0 store success score #owned82 isle_job run forceload add ^-48 ^-96
execute if score #chunk82 isle_job matches 0 unless score #owned82 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned83 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk83 isle_job run forceload query ^-48 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk83 isle_job matches 0 store success score #owned83 isle_job run forceload add ^-48 ^-80
execute if score #chunk83 isle_job matches 0 unless score #owned83 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned84 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk84 isle_job run forceload query ^-48 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk84 isle_job matches 0 store success score #owned84 isle_job run forceload add ^-48 ^-64
execute if score #chunk84 isle_job matches 0 unless score #owned84 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned85 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk85 isle_job run forceload query ^-48 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk85 isle_job matches 0 store success score #owned85 isle_job run forceload add ^-48 ^-48
execute if score #chunk85 isle_job matches 0 unless score #owned85 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned86 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk86 isle_job run forceload query ^-48 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk86 isle_job matches 0 store success score #owned86 isle_job run forceload add ^-48 ^-32
execute if score #chunk86 isle_job matches 0 unless score #owned86 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned87 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk87 isle_job run forceload query ^-48 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk87 isle_job matches 0 store success score #owned87 isle_job run forceload add ^-48 ^-16
execute if score #chunk87 isle_job matches 0 unless score #owned87 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned88 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk88 isle_job run forceload query ^-48 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk88 isle_job matches 0 store success score #owned88 isle_job run forceload add ^-48 ^0
execute if score #chunk88 isle_job matches 0 unless score #owned88 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned89 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk89 isle_job run forceload query ^-48 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk89 isle_job matches 0 store success score #owned89 isle_job run forceload add ^-48 ^16
execute if score #chunk89 isle_job matches 0 unless score #owned89 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned90 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk90 isle_job run forceload query ^-48 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk90 isle_job matches 0 store success score #owned90 isle_job run forceload add ^-48 ^32
execute if score #chunk90 isle_job matches 0 unless score #owned90 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned91 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk91 isle_job run forceload query ^-48 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk91 isle_job matches 0 store success score #owned91 isle_job run forceload add ^-48 ^48
execute if score #chunk91 isle_job matches 0 unless score #owned91 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned92 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk92 isle_job run forceload query ^-48 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk92 isle_job matches 0 store success score #owned92 isle_job run forceload add ^-48 ^64
execute if score #chunk92 isle_job matches 0 unless score #owned92 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned93 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk93 isle_job run forceload query ^-48 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk93 isle_job matches 0 store success score #owned93 isle_job run forceload add ^-48 ^80
execute if score #chunk93 isle_job matches 0 unless score #owned93 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned94 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk94 isle_job run forceload query ^-48 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk94 isle_job matches 0 store success score #owned94 isle_job run forceload add ^-48 ^96
execute if score #chunk94 isle_job matches 0 unless score #owned94 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned95 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk95 isle_job run forceload query ^-48 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk95 isle_job matches 0 store success score #owned95 isle_job run forceload add ^-48 ^112
execute if score #chunk95 isle_job matches 0 unless score #owned95 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned96 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk96 isle_job run forceload query ^-32 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk96 isle_job matches 0 store success score #owned96 isle_job run forceload add ^-32 ^-128
execute if score #chunk96 isle_job matches 0 unless score #owned96 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned97 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk97 isle_job run forceload query ^-32 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk97 isle_job matches 0 store success score #owned97 isle_job run forceload add ^-32 ^-112
execute if score #chunk97 isle_job matches 0 unless score #owned97 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned98 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk98 isle_job run forceload query ^-32 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk98 isle_job matches 0 store success score #owned98 isle_job run forceload add ^-32 ^-96
execute if score #chunk98 isle_job matches 0 unless score #owned98 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned99 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk99 isle_job run forceload query ^-32 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk99 isle_job matches 0 store success score #owned99 isle_job run forceload add ^-32 ^-80
execute if score #chunk99 isle_job matches 0 unless score #owned99 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned100 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk100 isle_job run forceload query ^-32 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk100 isle_job matches 0 store success score #owned100 isle_job run forceload add ^-32 ^-64
execute if score #chunk100 isle_job matches 0 unless score #owned100 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned101 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk101 isle_job run forceload query ^-32 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk101 isle_job matches 0 store success score #owned101 isle_job run forceload add ^-32 ^-48
execute if score #chunk101 isle_job matches 0 unless score #owned101 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned102 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk102 isle_job run forceload query ^-32 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk102 isle_job matches 0 store success score #owned102 isle_job run forceload add ^-32 ^-32
execute if score #chunk102 isle_job matches 0 unless score #owned102 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned103 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk103 isle_job run forceload query ^-32 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk103 isle_job matches 0 store success score #owned103 isle_job run forceload add ^-32 ^-16
execute if score #chunk103 isle_job matches 0 unless score #owned103 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned104 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk104 isle_job run forceload query ^-32 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk104 isle_job matches 0 store success score #owned104 isle_job run forceload add ^-32 ^0
execute if score #chunk104 isle_job matches 0 unless score #owned104 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned105 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk105 isle_job run forceload query ^-32 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk105 isle_job matches 0 store success score #owned105 isle_job run forceload add ^-32 ^16
execute if score #chunk105 isle_job matches 0 unless score #owned105 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned106 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk106 isle_job run forceload query ^-32 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk106 isle_job matches 0 store success score #owned106 isle_job run forceload add ^-32 ^32
execute if score #chunk106 isle_job matches 0 unless score #owned106 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned107 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk107 isle_job run forceload query ^-32 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk107 isle_job matches 0 store success score #owned107 isle_job run forceload add ^-32 ^48
execute if score #chunk107 isle_job matches 0 unless score #owned107 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned108 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk108 isle_job run forceload query ^-32 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk108 isle_job matches 0 store success score #owned108 isle_job run forceload add ^-32 ^64
execute if score #chunk108 isle_job matches 0 unless score #owned108 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned109 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk109 isle_job run forceload query ^-32 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk109 isle_job matches 0 store success score #owned109 isle_job run forceload add ^-32 ^80
execute if score #chunk109 isle_job matches 0 unless score #owned109 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned110 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk110 isle_job run forceload query ^-32 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk110 isle_job matches 0 store success score #owned110 isle_job run forceload add ^-32 ^96
execute if score #chunk110 isle_job matches 0 unless score #owned110 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned111 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk111 isle_job run forceload query ^-32 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk111 isle_job matches 0 store success score #owned111 isle_job run forceload add ^-32 ^112
execute if score #chunk111 isle_job matches 0 unless score #owned111 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned112 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk112 isle_job run forceload query ^-16 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk112 isle_job matches 0 store success score #owned112 isle_job run forceload add ^-16 ^-128
execute if score #chunk112 isle_job matches 0 unless score #owned112 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned113 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk113 isle_job run forceload query ^-16 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk113 isle_job matches 0 store success score #owned113 isle_job run forceload add ^-16 ^-112
execute if score #chunk113 isle_job matches 0 unless score #owned113 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned114 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk114 isle_job run forceload query ^-16 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk114 isle_job matches 0 store success score #owned114 isle_job run forceload add ^-16 ^-96
execute if score #chunk114 isle_job matches 0 unless score #owned114 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned115 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk115 isle_job run forceload query ^-16 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk115 isle_job matches 0 store success score #owned115 isle_job run forceload add ^-16 ^-80
execute if score #chunk115 isle_job matches 0 unless score #owned115 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned116 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk116 isle_job run forceload query ^-16 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk116 isle_job matches 0 store success score #owned116 isle_job run forceload add ^-16 ^-64
execute if score #chunk116 isle_job matches 0 unless score #owned116 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned117 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk117 isle_job run forceload query ^-16 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk117 isle_job matches 0 store success score #owned117 isle_job run forceload add ^-16 ^-48
execute if score #chunk117 isle_job matches 0 unless score #owned117 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned118 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk118 isle_job run forceload query ^-16 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk118 isle_job matches 0 store success score #owned118 isle_job run forceload add ^-16 ^-32
execute if score #chunk118 isle_job matches 0 unless score #owned118 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned119 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk119 isle_job run forceload query ^-16 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk119 isle_job matches 0 store success score #owned119 isle_job run forceload add ^-16 ^-16
execute if score #chunk119 isle_job matches 0 unless score #owned119 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned120 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk120 isle_job run forceload query ^-16 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk120 isle_job matches 0 store success score #owned120 isle_job run forceload add ^-16 ^0
execute if score #chunk120 isle_job matches 0 unless score #owned120 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned121 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk121 isle_job run forceload query ^-16 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk121 isle_job matches 0 store success score #owned121 isle_job run forceload add ^-16 ^16
execute if score #chunk121 isle_job matches 0 unless score #owned121 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned122 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk122 isle_job run forceload query ^-16 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk122 isle_job matches 0 store success score #owned122 isle_job run forceload add ^-16 ^32
execute if score #chunk122 isle_job matches 0 unless score #owned122 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned123 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk123 isle_job run forceload query ^-16 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk123 isle_job matches 0 store success score #owned123 isle_job run forceload add ^-16 ^48
execute if score #chunk123 isle_job matches 0 unless score #owned123 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned124 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk124 isle_job run forceload query ^-16 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk124 isle_job matches 0 store success score #owned124 isle_job run forceload add ^-16 ^64
execute if score #chunk124 isle_job matches 0 unless score #owned124 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned125 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk125 isle_job run forceload query ^-16 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk125 isle_job matches 0 store success score #owned125 isle_job run forceload add ^-16 ^80
execute if score #chunk125 isle_job matches 0 unless score #owned125 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned126 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk126 isle_job run forceload query ^-16 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk126 isle_job matches 0 store success score #owned126 isle_job run forceload add ^-16 ^96
execute if score #chunk126 isle_job matches 0 unless score #owned126 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned127 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk127 isle_job run forceload query ^-16 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk127 isle_job matches 0 store success score #owned127 isle_job run forceload add ^-16 ^112
execute if score #chunk127 isle_job matches 0 unless score #owned127 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned128 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk128 isle_job run forceload query ^0 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk128 isle_job matches 0 store success score #owned128 isle_job run forceload add ^0 ^-128
execute if score #chunk128 isle_job matches 0 unless score #owned128 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned129 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk129 isle_job run forceload query ^0 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk129 isle_job matches 0 store success score #owned129 isle_job run forceload add ^0 ^-112
execute if score #chunk129 isle_job matches 0 unless score #owned129 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned130 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk130 isle_job run forceload query ^0 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk130 isle_job matches 0 store success score #owned130 isle_job run forceload add ^0 ^-96
execute if score #chunk130 isle_job matches 0 unless score #owned130 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned131 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk131 isle_job run forceload query ^0 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk131 isle_job matches 0 store success score #owned131 isle_job run forceload add ^0 ^-80
execute if score #chunk131 isle_job matches 0 unless score #owned131 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned132 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk132 isle_job run forceload query ^0 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk132 isle_job matches 0 store success score #owned132 isle_job run forceload add ^0 ^-64
execute if score #chunk132 isle_job matches 0 unless score #owned132 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned133 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk133 isle_job run forceload query ^0 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk133 isle_job matches 0 store success score #owned133 isle_job run forceload add ^0 ^-48
execute if score #chunk133 isle_job matches 0 unless score #owned133 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned134 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk134 isle_job run forceload query ^0 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk134 isle_job matches 0 store success score #owned134 isle_job run forceload add ^0 ^-32
execute if score #chunk134 isle_job matches 0 unless score #owned134 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned135 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk135 isle_job run forceload query ^0 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk135 isle_job matches 0 store success score #owned135 isle_job run forceload add ^0 ^-16
execute if score #chunk135 isle_job matches 0 unless score #owned135 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned136 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk136 isle_job run forceload query ^0 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk136 isle_job matches 0 store success score #owned136 isle_job run forceload add ^0 ^0
execute if score #chunk136 isle_job matches 0 unless score #owned136 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned137 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk137 isle_job run forceload query ^0 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk137 isle_job matches 0 store success score #owned137 isle_job run forceload add ^0 ^16
execute if score #chunk137 isle_job matches 0 unless score #owned137 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned138 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk138 isle_job run forceload query ^0 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk138 isle_job matches 0 store success score #owned138 isle_job run forceload add ^0 ^32
execute if score #chunk138 isle_job matches 0 unless score #owned138 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned139 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk139 isle_job run forceload query ^0 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk139 isle_job matches 0 store success score #owned139 isle_job run forceload add ^0 ^48
execute if score #chunk139 isle_job matches 0 unless score #owned139 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned140 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk140 isle_job run forceload query ^0 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk140 isle_job matches 0 store success score #owned140 isle_job run forceload add ^0 ^64
execute if score #chunk140 isle_job matches 0 unless score #owned140 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned141 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk141 isle_job run forceload query ^0 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk141 isle_job matches 0 store success score #owned141 isle_job run forceload add ^0 ^80
execute if score #chunk141 isle_job matches 0 unless score #owned141 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned142 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk142 isle_job run forceload query ^0 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk142 isle_job matches 0 store success score #owned142 isle_job run forceload add ^0 ^96
execute if score #chunk142 isle_job matches 0 unless score #owned142 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned143 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk143 isle_job run forceload query ^0 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk143 isle_job matches 0 store success score #owned143 isle_job run forceload add ^0 ^112
execute if score #chunk143 isle_job matches 0 unless score #owned143 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned144 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk144 isle_job run forceload query ^16 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk144 isle_job matches 0 store success score #owned144 isle_job run forceload add ^16 ^-128
execute if score #chunk144 isle_job matches 0 unless score #owned144 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned145 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk145 isle_job run forceload query ^16 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk145 isle_job matches 0 store success score #owned145 isle_job run forceload add ^16 ^-112
execute if score #chunk145 isle_job matches 0 unless score #owned145 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned146 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk146 isle_job run forceload query ^16 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk146 isle_job matches 0 store success score #owned146 isle_job run forceload add ^16 ^-96
execute if score #chunk146 isle_job matches 0 unless score #owned146 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned147 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk147 isle_job run forceload query ^16 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk147 isle_job matches 0 store success score #owned147 isle_job run forceload add ^16 ^-80
execute if score #chunk147 isle_job matches 0 unless score #owned147 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned148 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk148 isle_job run forceload query ^16 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk148 isle_job matches 0 store success score #owned148 isle_job run forceload add ^16 ^-64
execute if score #chunk148 isle_job matches 0 unless score #owned148 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned149 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk149 isle_job run forceload query ^16 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk149 isle_job matches 0 store success score #owned149 isle_job run forceload add ^16 ^-48
execute if score #chunk149 isle_job matches 0 unless score #owned149 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned150 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk150 isle_job run forceload query ^16 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk150 isle_job matches 0 store success score #owned150 isle_job run forceload add ^16 ^-32
execute if score #chunk150 isle_job matches 0 unless score #owned150 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned151 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk151 isle_job run forceload query ^16 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk151 isle_job matches 0 store success score #owned151 isle_job run forceload add ^16 ^-16
execute if score #chunk151 isle_job matches 0 unless score #owned151 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned152 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk152 isle_job run forceload query ^16 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk152 isle_job matches 0 store success score #owned152 isle_job run forceload add ^16 ^0
execute if score #chunk152 isle_job matches 0 unless score #owned152 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned153 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk153 isle_job run forceload query ^16 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk153 isle_job matches 0 store success score #owned153 isle_job run forceload add ^16 ^16
execute if score #chunk153 isle_job matches 0 unless score #owned153 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned154 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk154 isle_job run forceload query ^16 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk154 isle_job matches 0 store success score #owned154 isle_job run forceload add ^16 ^32
execute if score #chunk154 isle_job matches 0 unless score #owned154 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned155 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk155 isle_job run forceload query ^16 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk155 isle_job matches 0 store success score #owned155 isle_job run forceload add ^16 ^48
execute if score #chunk155 isle_job matches 0 unless score #owned155 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned156 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk156 isle_job run forceload query ^16 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk156 isle_job matches 0 store success score #owned156 isle_job run forceload add ^16 ^64
execute if score #chunk156 isle_job matches 0 unless score #owned156 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned157 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk157 isle_job run forceload query ^16 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk157 isle_job matches 0 store success score #owned157 isle_job run forceload add ^16 ^80
execute if score #chunk157 isle_job matches 0 unless score #owned157 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned158 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk158 isle_job run forceload query ^16 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk158 isle_job matches 0 store success score #owned158 isle_job run forceload add ^16 ^96
execute if score #chunk158 isle_job matches 0 unless score #owned158 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned159 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk159 isle_job run forceload query ^16 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk159 isle_job matches 0 store success score #owned159 isle_job run forceload add ^16 ^112
execute if score #chunk159 isle_job matches 0 unless score #owned159 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned160 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk160 isle_job run forceload query ^32 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk160 isle_job matches 0 store success score #owned160 isle_job run forceload add ^32 ^-128
execute if score #chunk160 isle_job matches 0 unless score #owned160 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned161 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk161 isle_job run forceload query ^32 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk161 isle_job matches 0 store success score #owned161 isle_job run forceload add ^32 ^-112
execute if score #chunk161 isle_job matches 0 unless score #owned161 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned162 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk162 isle_job run forceload query ^32 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk162 isle_job matches 0 store success score #owned162 isle_job run forceload add ^32 ^-96
execute if score #chunk162 isle_job matches 0 unless score #owned162 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned163 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk163 isle_job run forceload query ^32 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk163 isle_job matches 0 store success score #owned163 isle_job run forceload add ^32 ^-80
execute if score #chunk163 isle_job matches 0 unless score #owned163 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned164 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk164 isle_job run forceload query ^32 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk164 isle_job matches 0 store success score #owned164 isle_job run forceload add ^32 ^-64
execute if score #chunk164 isle_job matches 0 unless score #owned164 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned165 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk165 isle_job run forceload query ^32 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk165 isle_job matches 0 store success score #owned165 isle_job run forceload add ^32 ^-48
execute if score #chunk165 isle_job matches 0 unless score #owned165 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned166 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk166 isle_job run forceload query ^32 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk166 isle_job matches 0 store success score #owned166 isle_job run forceload add ^32 ^-32
execute if score #chunk166 isle_job matches 0 unless score #owned166 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned167 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk167 isle_job run forceload query ^32 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk167 isle_job matches 0 store success score #owned167 isle_job run forceload add ^32 ^-16
execute if score #chunk167 isle_job matches 0 unless score #owned167 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned168 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk168 isle_job run forceload query ^32 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk168 isle_job matches 0 store success score #owned168 isle_job run forceload add ^32 ^0
execute if score #chunk168 isle_job matches 0 unless score #owned168 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned169 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk169 isle_job run forceload query ^32 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk169 isle_job matches 0 store success score #owned169 isle_job run forceload add ^32 ^16
execute if score #chunk169 isle_job matches 0 unless score #owned169 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned170 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk170 isle_job run forceload query ^32 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk170 isle_job matches 0 store success score #owned170 isle_job run forceload add ^32 ^32
execute if score #chunk170 isle_job matches 0 unless score #owned170 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned171 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk171 isle_job run forceload query ^32 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk171 isle_job matches 0 store success score #owned171 isle_job run forceload add ^32 ^48
execute if score #chunk171 isle_job matches 0 unless score #owned171 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned172 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk172 isle_job run forceload query ^32 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk172 isle_job matches 0 store success score #owned172 isle_job run forceload add ^32 ^64
execute if score #chunk172 isle_job matches 0 unless score #owned172 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned173 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk173 isle_job run forceload query ^32 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk173 isle_job matches 0 store success score #owned173 isle_job run forceload add ^32 ^80
execute if score #chunk173 isle_job matches 0 unless score #owned173 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned174 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk174 isle_job run forceload query ^32 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk174 isle_job matches 0 store success score #owned174 isle_job run forceload add ^32 ^96
execute if score #chunk174 isle_job matches 0 unless score #owned174 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned175 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk175 isle_job run forceload query ^32 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk175 isle_job matches 0 store success score #owned175 isle_job run forceload add ^32 ^112
execute if score #chunk175 isle_job matches 0 unless score #owned175 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned176 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk176 isle_job run forceload query ^48 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk176 isle_job matches 0 store success score #owned176 isle_job run forceload add ^48 ^-128
execute if score #chunk176 isle_job matches 0 unless score #owned176 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned177 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk177 isle_job run forceload query ^48 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk177 isle_job matches 0 store success score #owned177 isle_job run forceload add ^48 ^-112
execute if score #chunk177 isle_job matches 0 unless score #owned177 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned178 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk178 isle_job run forceload query ^48 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk178 isle_job matches 0 store success score #owned178 isle_job run forceload add ^48 ^-96
execute if score #chunk178 isle_job matches 0 unless score #owned178 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned179 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk179 isle_job run forceload query ^48 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk179 isle_job matches 0 store success score #owned179 isle_job run forceload add ^48 ^-80
execute if score #chunk179 isle_job matches 0 unless score #owned179 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned180 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk180 isle_job run forceload query ^48 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk180 isle_job matches 0 store success score #owned180 isle_job run forceload add ^48 ^-64
execute if score #chunk180 isle_job matches 0 unless score #owned180 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned181 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk181 isle_job run forceload query ^48 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk181 isle_job matches 0 store success score #owned181 isle_job run forceload add ^48 ^-48
execute if score #chunk181 isle_job matches 0 unless score #owned181 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned182 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk182 isle_job run forceload query ^48 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk182 isle_job matches 0 store success score #owned182 isle_job run forceload add ^48 ^-32
execute if score #chunk182 isle_job matches 0 unless score #owned182 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned183 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk183 isle_job run forceload query ^48 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk183 isle_job matches 0 store success score #owned183 isle_job run forceload add ^48 ^-16
execute if score #chunk183 isle_job matches 0 unless score #owned183 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned184 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk184 isle_job run forceload query ^48 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk184 isle_job matches 0 store success score #owned184 isle_job run forceload add ^48 ^0
execute if score #chunk184 isle_job matches 0 unless score #owned184 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned185 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk185 isle_job run forceload query ^48 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk185 isle_job matches 0 store success score #owned185 isle_job run forceload add ^48 ^16
execute if score #chunk185 isle_job matches 0 unless score #owned185 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned186 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk186 isle_job run forceload query ^48 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk186 isle_job matches 0 store success score #owned186 isle_job run forceload add ^48 ^32
execute if score #chunk186 isle_job matches 0 unless score #owned186 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned187 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk187 isle_job run forceload query ^48 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk187 isle_job matches 0 store success score #owned187 isle_job run forceload add ^48 ^48
execute if score #chunk187 isle_job matches 0 unless score #owned187 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned188 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk188 isle_job run forceload query ^48 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk188 isle_job matches 0 store success score #owned188 isle_job run forceload add ^48 ^64
execute if score #chunk188 isle_job matches 0 unless score #owned188 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned189 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk189 isle_job run forceload query ^48 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk189 isle_job matches 0 store success score #owned189 isle_job run forceload add ^48 ^80
execute if score #chunk189 isle_job matches 0 unless score #owned189 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned190 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk190 isle_job run forceload query ^48 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk190 isle_job matches 0 store success score #owned190 isle_job run forceload add ^48 ^96
execute if score #chunk190 isle_job matches 0 unless score #owned190 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned191 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk191 isle_job run forceload query ^48 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk191 isle_job matches 0 store success score #owned191 isle_job run forceload add ^48 ^112
execute if score #chunk191 isle_job matches 0 unless score #owned191 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned192 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk192 isle_job run forceload query ^64 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk192 isle_job matches 0 store success score #owned192 isle_job run forceload add ^64 ^-128
execute if score #chunk192 isle_job matches 0 unless score #owned192 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned193 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk193 isle_job run forceload query ^64 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk193 isle_job matches 0 store success score #owned193 isle_job run forceload add ^64 ^-112
execute if score #chunk193 isle_job matches 0 unless score #owned193 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned194 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk194 isle_job run forceload query ^64 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk194 isle_job matches 0 store success score #owned194 isle_job run forceload add ^64 ^-96
execute if score #chunk194 isle_job matches 0 unless score #owned194 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned195 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk195 isle_job run forceload query ^64 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk195 isle_job matches 0 store success score #owned195 isle_job run forceload add ^64 ^-80
execute if score #chunk195 isle_job matches 0 unless score #owned195 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned196 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk196 isle_job run forceload query ^64 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk196 isle_job matches 0 store success score #owned196 isle_job run forceload add ^64 ^-64
execute if score #chunk196 isle_job matches 0 unless score #owned196 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned197 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk197 isle_job run forceload query ^64 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk197 isle_job matches 0 store success score #owned197 isle_job run forceload add ^64 ^-48
execute if score #chunk197 isle_job matches 0 unless score #owned197 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned198 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk198 isle_job run forceload query ^64 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk198 isle_job matches 0 store success score #owned198 isle_job run forceload add ^64 ^-32
execute if score #chunk198 isle_job matches 0 unless score #owned198 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned199 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk199 isle_job run forceload query ^64 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk199 isle_job matches 0 store success score #owned199 isle_job run forceload add ^64 ^-16
execute if score #chunk199 isle_job matches 0 unless score #owned199 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned200 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk200 isle_job run forceload query ^64 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk200 isle_job matches 0 store success score #owned200 isle_job run forceload add ^64 ^0
execute if score #chunk200 isle_job matches 0 unless score #owned200 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned201 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk201 isle_job run forceload query ^64 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk201 isle_job matches 0 store success score #owned201 isle_job run forceload add ^64 ^16
execute if score #chunk201 isle_job matches 0 unless score #owned201 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned202 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk202 isle_job run forceload query ^64 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk202 isle_job matches 0 store success score #owned202 isle_job run forceload add ^64 ^32
execute if score #chunk202 isle_job matches 0 unless score #owned202 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned203 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk203 isle_job run forceload query ^64 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk203 isle_job matches 0 store success score #owned203 isle_job run forceload add ^64 ^48
execute if score #chunk203 isle_job matches 0 unless score #owned203 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned204 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk204 isle_job run forceload query ^64 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk204 isle_job matches 0 store success score #owned204 isle_job run forceload add ^64 ^64
execute if score #chunk204 isle_job matches 0 unless score #owned204 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned205 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk205 isle_job run forceload query ^64 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk205 isle_job matches 0 store success score #owned205 isle_job run forceload add ^64 ^80
execute if score #chunk205 isle_job matches 0 unless score #owned205 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned206 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk206 isle_job run forceload query ^64 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk206 isle_job matches 0 store success score #owned206 isle_job run forceload add ^64 ^96
execute if score #chunk206 isle_job matches 0 unless score #owned206 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned207 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk207 isle_job run forceload query ^64 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk207 isle_job matches 0 store success score #owned207 isle_job run forceload add ^64 ^112
execute if score #chunk207 isle_job matches 0 unless score #owned207 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned208 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk208 isle_job run forceload query ^80 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk208 isle_job matches 0 store success score #owned208 isle_job run forceload add ^80 ^-128
execute if score #chunk208 isle_job matches 0 unless score #owned208 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned209 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk209 isle_job run forceload query ^80 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk209 isle_job matches 0 store success score #owned209 isle_job run forceload add ^80 ^-112
execute if score #chunk209 isle_job matches 0 unless score #owned209 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned210 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk210 isle_job run forceload query ^80 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk210 isle_job matches 0 store success score #owned210 isle_job run forceload add ^80 ^-96
execute if score #chunk210 isle_job matches 0 unless score #owned210 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned211 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk211 isle_job run forceload query ^80 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk211 isle_job matches 0 store success score #owned211 isle_job run forceload add ^80 ^-80
execute if score #chunk211 isle_job matches 0 unless score #owned211 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned212 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk212 isle_job run forceload query ^80 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk212 isle_job matches 0 store success score #owned212 isle_job run forceload add ^80 ^-64
execute if score #chunk212 isle_job matches 0 unless score #owned212 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned213 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk213 isle_job run forceload query ^80 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk213 isle_job matches 0 store success score #owned213 isle_job run forceload add ^80 ^-48
execute if score #chunk213 isle_job matches 0 unless score #owned213 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned214 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk214 isle_job run forceload query ^80 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk214 isle_job matches 0 store success score #owned214 isle_job run forceload add ^80 ^-32
execute if score #chunk214 isle_job matches 0 unless score #owned214 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned215 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk215 isle_job run forceload query ^80 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk215 isle_job matches 0 store success score #owned215 isle_job run forceload add ^80 ^-16
execute if score #chunk215 isle_job matches 0 unless score #owned215 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned216 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk216 isle_job run forceload query ^80 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk216 isle_job matches 0 store success score #owned216 isle_job run forceload add ^80 ^0
execute if score #chunk216 isle_job matches 0 unless score #owned216 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned217 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk217 isle_job run forceload query ^80 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk217 isle_job matches 0 store success score #owned217 isle_job run forceload add ^80 ^16
execute if score #chunk217 isle_job matches 0 unless score #owned217 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned218 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk218 isle_job run forceload query ^80 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk218 isle_job matches 0 store success score #owned218 isle_job run forceload add ^80 ^32
execute if score #chunk218 isle_job matches 0 unless score #owned218 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned219 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk219 isle_job run forceload query ^80 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk219 isle_job matches 0 store success score #owned219 isle_job run forceload add ^80 ^48
execute if score #chunk219 isle_job matches 0 unless score #owned219 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned220 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk220 isle_job run forceload query ^80 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk220 isle_job matches 0 store success score #owned220 isle_job run forceload add ^80 ^64
execute if score #chunk220 isle_job matches 0 unless score #owned220 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned221 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk221 isle_job run forceload query ^80 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk221 isle_job matches 0 store success score #owned221 isle_job run forceload add ^80 ^80
execute if score #chunk221 isle_job matches 0 unless score #owned221 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned222 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk222 isle_job run forceload query ^80 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk222 isle_job matches 0 store success score #owned222 isle_job run forceload add ^80 ^96
execute if score #chunk222 isle_job matches 0 unless score #owned222 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned223 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk223 isle_job run forceload query ^80 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk223 isle_job matches 0 store success score #owned223 isle_job run forceload add ^80 ^112
execute if score #chunk223 isle_job matches 0 unless score #owned223 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned224 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk224 isle_job run forceload query ^96 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk224 isle_job matches 0 store success score #owned224 isle_job run forceload add ^96 ^-128
execute if score #chunk224 isle_job matches 0 unless score #owned224 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned225 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk225 isle_job run forceload query ^96 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk225 isle_job matches 0 store success score #owned225 isle_job run forceload add ^96 ^-112
execute if score #chunk225 isle_job matches 0 unless score #owned225 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned226 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk226 isle_job run forceload query ^96 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk226 isle_job matches 0 store success score #owned226 isle_job run forceload add ^96 ^-96
execute if score #chunk226 isle_job matches 0 unless score #owned226 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned227 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk227 isle_job run forceload query ^96 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk227 isle_job matches 0 store success score #owned227 isle_job run forceload add ^96 ^-80
execute if score #chunk227 isle_job matches 0 unless score #owned227 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned228 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk228 isle_job run forceload query ^96 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk228 isle_job matches 0 store success score #owned228 isle_job run forceload add ^96 ^-64
execute if score #chunk228 isle_job matches 0 unless score #owned228 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned229 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk229 isle_job run forceload query ^96 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk229 isle_job matches 0 store success score #owned229 isle_job run forceload add ^96 ^-48
execute if score #chunk229 isle_job matches 0 unless score #owned229 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned230 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk230 isle_job run forceload query ^96 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk230 isle_job matches 0 store success score #owned230 isle_job run forceload add ^96 ^-32
execute if score #chunk230 isle_job matches 0 unless score #owned230 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned231 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk231 isle_job run forceload query ^96 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk231 isle_job matches 0 store success score #owned231 isle_job run forceload add ^96 ^-16
execute if score #chunk231 isle_job matches 0 unless score #owned231 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned232 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk232 isle_job run forceload query ^96 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk232 isle_job matches 0 store success score #owned232 isle_job run forceload add ^96 ^0
execute if score #chunk232 isle_job matches 0 unless score #owned232 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned233 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk233 isle_job run forceload query ^96 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk233 isle_job matches 0 store success score #owned233 isle_job run forceload add ^96 ^16
execute if score #chunk233 isle_job matches 0 unless score #owned233 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned234 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk234 isle_job run forceload query ^96 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk234 isle_job matches 0 store success score #owned234 isle_job run forceload add ^96 ^32
execute if score #chunk234 isle_job matches 0 unless score #owned234 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned235 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk235 isle_job run forceload query ^96 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk235 isle_job matches 0 store success score #owned235 isle_job run forceload add ^96 ^48
execute if score #chunk235 isle_job matches 0 unless score #owned235 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned236 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk236 isle_job run forceload query ^96 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk236 isle_job matches 0 store success score #owned236 isle_job run forceload add ^96 ^64
execute if score #chunk236 isle_job matches 0 unless score #owned236 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned237 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk237 isle_job run forceload query ^96 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk237 isle_job matches 0 store success score #owned237 isle_job run forceload add ^96 ^80
execute if score #chunk237 isle_job matches 0 unless score #owned237 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned238 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk238 isle_job run forceload query ^96 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk238 isle_job matches 0 store success score #owned238 isle_job run forceload add ^96 ^96
execute if score #chunk238 isle_job matches 0 unless score #owned238 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned239 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk239 isle_job run forceload query ^96 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk239 isle_job matches 0 store success score #owned239 isle_job run forceload add ^96 ^112
execute if score #chunk239 isle_job matches 0 unless score #owned239 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned240 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk240 isle_job run forceload query ^112 ^-128
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk240 isle_job matches 0 store success score #owned240 isle_job run forceload add ^112 ^-128
execute if score #chunk240 isle_job matches 0 unless score #owned240 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned241 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk241 isle_job run forceload query ^112 ^-112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk241 isle_job matches 0 store success score #owned241 isle_job run forceload add ^112 ^-112
execute if score #chunk241 isle_job matches 0 unless score #owned241 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned242 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk242 isle_job run forceload query ^112 ^-96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk242 isle_job matches 0 store success score #owned242 isle_job run forceload add ^112 ^-96
execute if score #chunk242 isle_job matches 0 unless score #owned242 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned243 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk243 isle_job run forceload query ^112 ^-80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk243 isle_job matches 0 store success score #owned243 isle_job run forceload add ^112 ^-80
execute if score #chunk243 isle_job matches 0 unless score #owned243 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned244 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk244 isle_job run forceload query ^112 ^-64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk244 isle_job matches 0 store success score #owned244 isle_job run forceload add ^112 ^-64
execute if score #chunk244 isle_job matches 0 unless score #owned244 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned245 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk245 isle_job run forceload query ^112 ^-48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk245 isle_job matches 0 store success score #owned245 isle_job run forceload add ^112 ^-48
execute if score #chunk245 isle_job matches 0 unless score #owned245 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned246 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk246 isle_job run forceload query ^112 ^-32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk246 isle_job matches 0 store success score #owned246 isle_job run forceload add ^112 ^-32
execute if score #chunk246 isle_job matches 0 unless score #owned246 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned247 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk247 isle_job run forceload query ^112 ^-16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk247 isle_job matches 0 store success score #owned247 isle_job run forceload add ^112 ^-16
execute if score #chunk247 isle_job matches 0 unless score #owned247 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned248 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk248 isle_job run forceload query ^112 ^0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk248 isle_job matches 0 store success score #owned248 isle_job run forceload add ^112 ^0
execute if score #chunk248 isle_job matches 0 unless score #owned248 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned249 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk249 isle_job run forceload query ^112 ^16
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk249 isle_job matches 0 store success score #owned249 isle_job run forceload add ^112 ^16
execute if score #chunk249 isle_job matches 0 unless score #owned249 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned250 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk250 isle_job run forceload query ^112 ^32
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk250 isle_job matches 0 store success score #owned250 isle_job run forceload add ^112 ^32
execute if score #chunk250 isle_job matches 0 unless score #owned250 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned251 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk251 isle_job run forceload query ^112 ^48
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk251 isle_job matches 0 store success score #owned251 isle_job run forceload add ^112 ^48
execute if score #chunk251 isle_job matches 0 unless score #owned251 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned252 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk252 isle_job run forceload query ^112 ^64
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk252 isle_job matches 0 store success score #owned252 isle_job run forceload add ^112 ^64
execute if score #chunk252 isle_job matches 0 unless score #owned252 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned253 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk253 isle_job run forceload query ^112 ^80
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk253 isle_job matches 0 store success score #owned253 isle_job run forceload add ^112 ^80
execute if score #chunk253 isle_job matches 0 unless score #owned253 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned254 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk254 isle_job run forceload query ^112 ^96
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk254 isle_job matches 0 store success score #owned254 isle_job run forceload add ^112 ^96
execute if score #chunk254 isle_job matches 0 unless score #owned254 isle_job matches 1 run scoreboard players set #tickets isle_job 0
scoreboard players set #owned255 isle_job 0
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] store success score #chunk255 isle_job run forceload query ^112 ^112
execute in minecraft:overworld positioned ^scores.isle_job[#px] ^scores.isle_job[#py] ^scores.isle_job[#pz] if score #chunk255 isle_job matches 0 store success score #owned255 isle_job run forceload add ^112 ^112
execute if score #chunk255 isle_job matches 0 unless score #owned255 isle_job matches 1 run scoreboard players set #tickets isle_job 0
