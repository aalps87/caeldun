package caeldun.mochila;

import com.khofonyx.encumbered.datamaps.EncumberedDataMaps;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.items.IItemHandler;

/** Peso do jogador igual ao do Encumbered, mas o que está dentro de uma mochila pesa a metade. */
public final class Peso {
    public static final float FATOR_MOCHILA = 0.5f;

    public static float doJogador(Player p) {
        float total = 0;
        for (ItemStack s : p.getInventory().items) total += doStack(s, 1f);
        for (ItemStack s : p.getArmorSlots()) total += doStack(s, 1f);
        total += doStack(p.getOffhandItem(), 1f);
        total += doStack(p.containerMenu.getCarried(), 1f);
        return total;
    }

    static float doStack(ItemStack s, float fator) {
        if (s.isEmpty()) return 0;
        float total = EncumberedDataMaps.getWeight(s.getItemHolder()) * s.getCount() * fator;
        IItemHandler conteudo = s.getCapability(Capabilities.ItemHandler.ITEM);
        if (conteudo != null) {
            // mochila dentro de mochila (upgrade Inception) cai pela metade de novo
            float f = ehMochila(s) ? fator * FATOR_MOCHILA : fator;
            for (int i = 0; i < conteudo.getSlots(); i++) total += doStack(conteudo.getStackInSlot(i), f);
        }
        return total;
    }

    static boolean ehMochila(ItemStack s) {
        return "sophisticatedbackpacks".equals(BuiltInRegistries.ITEM.getKey(s.getItem()).getNamespace());
    }
}
