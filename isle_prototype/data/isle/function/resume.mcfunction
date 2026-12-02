execute if score #active isle_job matches 1 if score #build_version isle_job matches 1 run function isle:continue
execute if score #active isle_job matches 1 unless score #build_version isle_job matches 1 run function isle:incompatible
