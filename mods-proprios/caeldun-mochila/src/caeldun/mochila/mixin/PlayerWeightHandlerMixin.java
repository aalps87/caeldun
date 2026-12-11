package caeldun.mochila.mixin;

import caeldun.mochila.Peso;
import com.khofonyx.encumbered.common.events.PlayerWeightHandler;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

// calculateWeight é a única conta usada pela barra, pelo pickup e pela montaria
@Mixin(value = PlayerWeightHandler.class, remap = false)
public abstract class PlayerWeightHandlerMixin {
    @Inject(method = "calculateWeight", at = @At("HEAD"), cancellable = true)
    private static void caeldun$mochilaPelaMetade(Player player, CallbackInfoReturnable<Float> cir) {
        cir.setReturnValue(Peso.doJogador(player));
    }
}
