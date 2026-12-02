execute if score #active salmon_job matches 1 if score #build_version salmon_job matches 1 run function salmon:continue
execute if score #active salmon_job matches 1 unless score #build_version salmon_job matches 1 run function salmon:incompatible
