execute if score #active harbor_job matches 1 if score #build_version harbor_job matches 14 run function harbor:continue
execute if score #active harbor_job matches 1 unless score #build_version harbor_job matches 14 run function harbor:incompatible
