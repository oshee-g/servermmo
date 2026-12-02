execute if score #done salmon_job matches 1 unless score #active salmon_job matches 1 in minecraft:overworld run tp @s 2014 148 2000
execute unless score #done salmon_job matches 1 run tellraw @s {"text":"[Река] Сначала дождись завершения стройки. /function salmon:status","color":"yellow"}
