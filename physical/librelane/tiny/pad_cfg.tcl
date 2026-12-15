# IHP SG13G2 supply pads are physical-only cells and are not retained by Yosys.
# Tiny ships two core and two IO supply pairs per pad-ring side (8/8/8/8).
set db_block [ord::get_db_block]
set escaped_supply_names [dict create]
foreach {kind master count} {
    vdd sg13g2_IOPadVdd 8
    vss sg13g2_IOPadVss 8
    iovdd sg13g2_IOPadIOVdd 8
    iovss sg13g2_IOPadIOVss 8
} {
    for {set index 0} {$index < $count} {incr index} {
        dict set escaped_supply_names [format {%s_pads\[%d\].%s_pad} $kind $index $kind] ""
    }
}
set escaped_supply_instances [dict create]
foreach candidate [$db_block getInsts] {
    set candidate_name [$candidate getName]
    if {[dict exists $escaped_supply_names $candidate_name]} {
        dict set escaped_supply_instances $candidate_name $candidate
    }
}
foreach {kind master count} {
    vdd sg13g2_IOPadVdd 8
    vss sg13g2_IOPadVss 8
    iovdd sg13g2_IOPadIOVdd 8
    iovss sg13g2_IOPadIOVss 8
} {
    for {set index 0} {$index < $count} {incr index} {
        set instance_name [format {%s_pads[%d].%s_pad} $kind $index $kind]
        set escaped_instance_name [format {%s_pads\[%d\].%s_pad} $kind $index $kind]
        set escaped_instance "NULL"
        if {[dict exists $escaped_supply_instances $escaped_instance_name]} {
            set escaped_instance [dict get $escaped_supply_instances $escaped_instance_name]
        }
        set canonical_instance [$db_block findInst $instance_name]
        if {$escaped_instance != "NULL" && $canonical_instance != "NULL"} {
            error "duplicate supply pad instances: $escaped_instance_name and $instance_name"
        }
        if {$escaped_instance != "NULL"} {
            $escaped_instance rename $instance_name
        } elseif {$canonical_instance == "NULL"} {
            set temporary_name [format {__retrosoc_tiny_%s_supply_%d} $kind $index]
            if {[$db_block findInst $temporary_name] != "NULL"} {
                error "temporary supply pad name is already used: $temporary_name"
            }
            make_instance $temporary_name $master
            set created_instance [$db_block findInst $temporary_name]
            if {$created_instance == "NULL"} {
                error "failed to create supply pad: $instance_name"
            }
            $created_instance rename $instance_name
        }
    }
}
source $::env(SCRIPTS_DIR)/openroad/common/pad_cfg.tcl
