package com.oshee.isle;

import net.minecraft.core.registries.BuiltinRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.BlockState;
import net.minecraft.world.level.block.state.Property;

/**
 * Parses a block-state string of the form {@code id} or
 * {@code id[prop=value,prop=value]} (the format emitted by the Python
 * generator) into a resolved {@link BlockState}.
 *
 * Only the few properties the island uses (axis, facing, berries) appear,
 * but the resolver is generic: it matches each property value by its
 * serialized name against the property's possible values, which covers
 * enum-based properties (StringRepresentable) and boolean/integer ones.
 */
public final class BlockStateParser {

    private BlockStateParser() {
    }

    public static BlockState parse(String s) {
        String idPart = s;
        String propsPart = null;
        int idx = s.indexOf('[');
        if (idx >= 0) {
            idPart = s.substring(0, idx);
            propsPart = s.substring(idx + 1, s.length() - 1); // strip trailing ]
        }

        ResourceLocation id = new ResourceLocation(idPart);
        Block block = BuiltinRegistries.BLOCK.getOptional(id).orElse(null);
        if (block == null) {
            throw new IllegalArgumentException("Unknown block: " + idPart);
        }
        BlockState state = block.defaultBlockState();

        if (propsPart != null && !propsPart.isEmpty()) {
            for (String part : propsPart.split(",")) {
                int eq = part.indexOf('=');
                if (eq < 0) continue;
                String name = part.substring(0, eq);
                String value = part.substring(eq + 1);

                Property<?> prop = null;
                for (Property<?> p : block.getStateDefinition().getProperties()) {
                    if (p.getName().equals(name)) {
                        prop = p;
                        break;
                    }
                }
                if (prop == null) continue;

                Object resolved = resolve(prop, value);
                if (resolved != null) {
                    state = apply(state, prop, resolved);
                }
            }
        }
        return state;
    }

    private static Object resolve(Property<?> prop, String value) {
        for (Object v : prop.getPossibleValues()) {
            if (v instanceof StringRepresentable sr
                    && sr.getSerializedName().equals(value)) {
                return v;
            }
            if (v instanceof Boolean b && String.valueOf(b).equals(value)) {
                return b;
            }
            if (v instanceof Integer n && String.valueOf(n).equals(value)) {
                return n;
            }
            if (String.valueOf(v).equals(value)) {
                return v;
            }
        }
        return null;
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static BlockState apply(BlockState state, Property<?> prop, Object value) {
        return state.setValue((Property) prop, value);
    }
}
