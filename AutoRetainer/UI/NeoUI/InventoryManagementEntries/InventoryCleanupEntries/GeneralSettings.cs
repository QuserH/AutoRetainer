using AutoRetainer.Internal.InventoryManagement;
using ECommons.GameHelpers;
using TerraFX.Interop.Windows;

namespace AutoRetainer.UI.NeoUI.InventoryManagementEntries.InventoryCleanupEntries;
public class GeneralSettings : InventoryManagementBase
{
    public override string Name { get; } = "背包清理/一般设置";

    private GeneralSettings()
    {
        Builder = InventoryCleanupCommon.CreateCleanupHeaderBuilder()
            .Section(Name)
            .Checkbox($"自动打开雇员宝箱", () => ref InventoryCleanupCommon.SelectedPlan.IMEnableCofferAutoOpen, "仅多角色模式。登出前会自动打开所有宝箱，除非背包空间不足。")
            .Indent()
            .InputInt(100f, "单次开启最大数量", () => ref InventoryCleanupCommon.SelectedPlan.MaxCoffersAtOnce)
            .Unindent()
            .Checkbox($"启用将物品出售给雇员", () => ref InventoryCleanupCommon.SelectedPlan.IMEnableAutoVendor, "当 AutoRetainer 将雇员派往任务时，物品将依照背包清理方案自动出售。")
            .Checkbox($"启用向住宅 NPC 出售物品", () => ref InventoryCleanupCommon.SelectedPlan.IMEnableNpcSell, "当 AutoRetainer 进入住宅时，物品将依照背包清理方案出售。住宅 NPC 必须放置在住宅入口附近（非工房入口），进入后可立即互动。")
            .Indent()
            .Checkbox($"雇员可用时不使用住宅 NPC", () => ref InventoryCleanupCommon.SelectedPlan.IMSkipVendorIfRetainer)
            .Widget("立即出售", (x) =>
            {
                if(ImGuiEx.Button(x, Player.Interactable && InventoryCleanupCommon.SelectedPlan.IMEnableNpcSell && NpcSaleManager.GetValidNPC() != null && !IsOccupied() && !P.TaskManager.IsBusy))
                {
                    NpcSaleManager.EnqueueIfItemsPresent(true);
                }
            })
            .Unindent()
            .Checkbox($"自动分解物品", () => ref InventoryCleanupCommon.SelectedPlan.IMEnableItemDesynthesis)
            .Indent()
            .Widget("兵装库: ", t =>
            {
                ImGuiEx.TextV(t);
                ImGui.SameLine();
                ImGuiEx.RadioButtonBool("分解", "跳过", ref InventoryCleanupCommon.SelectedPlan.IMEnableItemDesynthesisFromArmory, true);
            })
            .Unindent()
            .Checkbox($"Enable context menu integration", () => ref InventoryCleanupCommon.SelectedPlan.IMEnableContextMenu)
            .Checkbox($"Allow selling/discarding items from Armory Chest", () => ref InventoryCleanupCommon.SelectedPlan.AllowSellFromArmory)
            .Checkbox("Deliver eligible items into Armoire when in Multi Mode", () => ref InventoryCleanupCommon.SelectedPlan.EnableCabinetAutoDelivery, "Items that are not in Armoire will be delivered there. Eligible items also will be excluded from being discarded, desynthesed, entrusted to retainers or delivered into grand company (only while you are running multi mode). This will trigger before Multi Mode Expert Delivery.")
            .Indent()
            .Checkbox("Only deliver non-gear items", () => ref InventoryCleanupCommon.SelectedPlan.CabinetOnlyNonGear, help:"Items that actually have stats won't be deposited into armoire")
            .Unindent()
            .Checkbox("Deliver eligible items into glamour dresser while in Multi Mode (requires Glamour log plugin)", () => ref InventoryCleanupCommon.SelectedPlan.EnableMirageAutoDelivery)
            .Checkbox($"Demo mode", () => ref InventoryCleanupCommon.SelectedPlan.IMDry, "Do not sell/discard items, instead print in chat what would be sold")
            ;
    }
}
