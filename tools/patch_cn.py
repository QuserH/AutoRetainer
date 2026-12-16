# -*- coding: utf-8 -*-
"""
AutoRetainer 汉化补丁脚本：重放 localize.py 无法处理的"手工结构性改动"。

用法（上游同步后）：
    python tools/localize.py     # 1. 词典自动翻译
    python tools/patch_cn.py     # 2. 重放本补丁

匹配原则：
- 普通 UI 文本按"localize 之后"的状态（中文）匹配
- ID / 嵌套插值 / Lang.cs（localize 跳过）按英文原文匹配
- 任何匹配失败都会报错并列出，提示人工处理（说明上游改动过该处）
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load_enum_dicts():
    return '''    internal static readonly ReadOnlyDictionary<OpenBellBehavior, string> OpenBellBehaviorNames = new(new Dictionary<OpenBellBehavior, string>()
    {
        { OpenBellBehavior.Do_nothing, "不执行任何操作" },
        { OpenBellBehavior.Enable_AutoRetainer, "启用 AutoRetainer" },
        { OpenBellBehavior.Disable_AutoRetainer, "禁用 AutoRetainer" },
        { OpenBellBehavior.Pause_AutoRetainer, "暂停 AutoRetainer" },
    });

    internal static readonly ReadOnlyDictionary<TaskCompletedBehavior, string> TaskCompletedBehaviorNames = new(new Dictionary<TaskCompletedBehavior, string>()
    {
        { TaskCompletedBehavior.Close_retainer_list_and_disable_plugin, "关闭雇员列表并禁用插件" },
        { TaskCompletedBehavior.Close_retainer_list_and_keep_plugin_enabled, "关闭雇员列表并保持插件启用" },
        { TaskCompletedBehavior.Stay_in_retainer_list_and_disable_plugin, "停留在雇员列表并禁用插件" },
        { TaskCompletedBehavior.Stay_in_retainer_list_and_keep_plugin_enabled, "停留在雇员列表并保持插件启用" },
    });

    internal static readonly ReadOnlyDictionary<CutsceneSkipMode, string> CutsceneSkipModeNames = new(new Dictionary<CutsceneSkipMode, string>()
    {
        { CutsceneSkipMode.Never, "从不" },
        { CutsceneSkipMode.When_Multi_Mode_is_on, "多角色模式开启时" },
        { CutsceneSkipMode.Always, "总是" },
    });

    internal static readonly ReadOnlyDictionary<VesselBehavior, string> VesselBehaviorNames = new(new Dictionary<VesselBehavior, string>()
    {
        { VesselBehavior.Finalize, "收尾（不再部署）" },
        { VesselBehavior.Redeploy, "重新部署" },
        { VesselBehavior.LevelUp, "升级" },
        { VesselBehavior.Unlock, "解锁" },
        { VesselBehavior.Use_plan, "使用方案" },
    });

    internal static readonly ReadOnlyDictionary<GCDeliveryType, string> GCDeliveryTypeNames = new(new Dictionary<GCDeliveryType, string>()
    {
        { GCDeliveryType.Disabled, "禁用" },
        { GCDeliveryType.Hide_Armoury_Chest_Items, "隐藏装备箱物品" },
        { GCDeliveryType.Hide_Gear_Set_Items, "隐藏套装物品" },
        { GCDeliveryType.Show_All_Items, "显示所有物品" },
    });

    internal static readonly ReadOnlyDictionary<MultiModeType, string> MultiModeTypeNames = new(new Dictionary<MultiModeType, string>()
    {
        { MultiModeType.Retainers, "雇员" },
        { MultiModeType.Submersibles, "潜水艇" },
        { MultiModeType.Everything, "全部" },
    });

    internal static readonly ReadOnlyDictionary<UnavailableVentureDisplay, string> UnavailableVentureDisplayNames = new(new Dictionary<UnavailableVentureDisplay, string>()
    {
        { UnavailableVentureDisplay.Hide, "隐藏" },
        { UnavailableVentureDisplay.Display, "显示" },
        { UnavailableVentureDisplay.Allow_selection, "允许选择" },
    });

    internal static readonly ReadOnlyDictionary<PlanCompleteBehavior, string> PlanCompleteBehaviorNames = new(new Dictionary<PlanCompleteBehavior, string>()
    {
        { PlanCompleteBehavior.Restart_plan, "重新开始方案" },
        { PlanCompleteBehavior.Assign_Quick_Venture, "指派快速探险" },
        { PlanCompleteBehavior.Do_nothing, "不执行任何操作" },
        { PlanCompleteBehavior.Repeat_last_venture, "重复上次的探险委托" },
    });

    internal static readonly ReadOnlyDictionary<GCExchangeCategoryTab, string> GCExchangeCategoryNames = new(new Dictionary<GCExchangeCategoryTab, string>()
    {
        { GCExchangeCategoryTab.Materiel, "军需品" },
        { GCExchangeCategoryTab.Weapons, "武器" },
        { GCExchangeCategoryTab.Armor, "防具" },
        { GCExchangeCategoryTab.Materials, "素材" },
    });

    internal static Dictionary<T, string> GetVesselPartNames<T>() where T : struct, Enum
    {
        return Enum.GetValues<T>().ToDictionary(x => x, x => ExcelItemHelper.GetName(Convert.ToUInt32(x)));
    }

'''

PATCHES = [
    # ============ 多角色模式雇员随机延迟 ============
    {
        "file": r"AutoRetainer\PluginData\Config.cs",
        "old": "    public int RetainerMenuDelay = 0;\n    public List<VenturePlan> SavedPlans = [];",
        "new": "    public int RetainerMenuDelay = 0;\n    public float MultiRetainerOperationDelayMinSeconds = 0;\n    public float MultiRetainerOperationDelayMaxSeconds = 0;\n    public float MultiRetainerExitDelayMinSeconds = 0;\n    public float MultiRetainerExitDelayMaxSeconds = 0;\n    public List<VenturePlan> SavedPlans = [];",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeRetainers.cs",
        "old": '        .Checkbox("等待探险完成", () => ref C.MultiModeRetainerConfiguration.MultiWaitForAll, "在多角色模式下，AutoRetainer 会等到所有雇员都回归后才切换至下一个角色。")',
        "new": '        .Checkbox("等待探险完成", () => ref C.MultiModeRetainerConfiguration.MultiWaitForAll, "在多角色模式下，AutoRetainer 会等到所有雇员都回归后才切换至下一个角色。")\n        .Widget(() =>\n        {\n            ImGuiEx.TextWrapped("雇员操作与切换角色的额外随机延迟（单位：秒，保留两位小数；最小值和最大值均为 0 表示不延迟）");\n            ImGui.SetNextItemWidth(120f);\n            ImGui.InputFloat("雇员操作延迟最小值", ref C.MultiRetainerOperationDelayMinSeconds, 0.01f, 0.10f, "%.2f");\n            ImGui.SetNextItemWidth(120f);\n            ImGui.InputFloat("雇员操作延迟最大值", ref C.MultiRetainerOperationDelayMaxSeconds, 0.01f, 0.10f, "%.2f");\n            ImGui.SetNextItemWidth(120f);\n            ImGui.InputFloat("关闭雇员界面并切换角色延迟最小值", ref C.MultiRetainerExitDelayMinSeconds, 0.01f, 0.10f, "%.2f");\n            ImGui.SetNextItemWidth(120f);\n            ImGui.InputFloat("关闭雇员界面并切换角色延迟最大值", ref C.MultiRetainerExitDelayMaxSeconds, 0.01f, 0.10f, "%.2f");\n            C.MultiRetainerOperationDelayMinSeconds = NormalizeDelay(C.MultiRetainerOperationDelayMinSeconds);\n            C.MultiRetainerOperationDelayMaxSeconds = Math.Max(C.MultiRetainerOperationDelayMinSeconds, NormalizeDelay(C.MultiRetainerOperationDelayMaxSeconds));\n            C.MultiRetainerExitDelayMinSeconds = NormalizeDelay(C.MultiRetainerExitDelayMinSeconds);\n            C.MultiRetainerExitDelayMaxSeconds = Math.Max(C.MultiRetainerExitDelayMinSeconds, NormalizeDelay(C.MultiRetainerExitDelayMaxSeconds));\n        })',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeRetainers.cs",
        "old": '        .Unindent();\n}',
        "new": '        .Unindent();\n\n    private static float NormalizeDelay(float seconds)\n    {\n        if(!float.IsFinite(seconds)) return 0f;\n        return Math.Clamp(MathF.Round(seconds, 2, MidpointRounding.AwayFromZero), 0f, 3600f);\n    }\n}',
    },
    {
        "file": r"AutoRetainer\Scheduler\SchedulerMain.cs",
        "old": "    internal static PluginEnableReason Reason { get; set; }\n\n    internal static bool? EnablePlugin",
        "new": "    internal static PluginEnableReason Reason { get; set; }\n\n    internal static int GetRandomDelayMilliseconds(float minimumSeconds, float maximumSeconds)\n    {\n        var minimumCentiseconds = ToCentiseconds(minimumSeconds);\n        var maximumCentiseconds = Math.Clamp(ToCentiseconds(maximumSeconds), minimumCentiseconds, 360000);\n        return (int)(Random.Shared.NextInt64(minimumCentiseconds, maximumCentiseconds + 1) * 10L);\n    }\n\n    private static int ToCentiseconds(float seconds)\n    {\n        if(!float.IsFinite(seconds)) return 0;\n        return (int)MathF.Round(Math.Clamp(seconds, 0f, 3600f) * 100f, MidpointRounding.AwayFromZero);\n    }\n\n    internal static bool? EnablePlugin",
    },
    {
        "file": r"AutoRetainer\Scheduler\SchedulerMain.cs",
        "old": "                                    if(C.RetainerMenuDelay > 0)\n                                    {\n                                        TaskWaitSelectString.Enqueue(C.RetainerMenuDelay);\n                                    }\n                                    P.TaskManager.Enqueue(RetainerHandlers.SelectQuit);",
        "new": "                                    if(C.RetainerMenuDelay > 0)\n                                    {\n                                        TaskWaitSelectString.Enqueue(C.RetainerMenuDelay);\n                                    }\n                                    if(Reason == PluginEnableReason.MultiMode)\n                                    {\n                                        P.TaskManager.EnqueueDelay(GetRandomDelayMilliseconds(C.MultiRetainerOperationDelayMinSeconds, C.MultiRetainerOperationDelayMaxSeconds));\n                                    }\n                                    P.TaskManager.Enqueue(RetainerHandlers.SelectQuit);",
    },
    {
        "file": r"AutoRetainer\Scheduler\SchedulerMain.cs",
        "old": "                                if((C.Stay5 || MultiMode.Active) && !Utils.IsAllCurrentCharacterRetainersHaveMoreThan5Mins())",
        "new": "                                if(C.Stay5 && !MultiMode.Active && !Utils.IsAllCurrentCharacterRetainersHaveMoreThan5Mins())",
    },
    {
        "file": r"AutoRetainer\Scheduler\SchedulerMain.cs",
        "old": "                                        DebugLog($\"Scheduling closing and disabling plugin as MultiMode is running\");\n                                        P.TaskManager.Enqueue(RetainerListHandlers.CloseRetainerList);\n                                        P.TaskManager.Enqueue(DisablePlugin);",
        "new": "                                        DebugLog($\"Scheduling closing and disabling plugin as MultiMode is running\");\n                                        P.TaskManager.Enqueue(RetainerListHandlers.CloseRetainerList);\n                                        P.TaskManager.EnqueueDelay(GetRandomDelayMilliseconds(C.MultiRetainerExitDelayMinSeconds, C.MultiRetainerExitDelayMaxSeconds));\n                                        P.TaskManager.Enqueue(DisablePlugin);",
    },
    {
        "file": r"AutoRetainer\Modules\Multi\MultiMode.cs",
        "old": "                            BlockInteraction(20);\n                            if(!Relog(next, out var error, RelogReason.MultiMode))",
        "new": "                            BlockInteraction(0);\n                            if(!Relog(next, out var error, RelogReason.MultiMode))",
    },
    {
        "file": r"AutoRetainer\Modules\Multi\MultiMode.cs",
        "old": "                                BlockInteraction(20);\n                                if(!Relog(null, out var error, RelogReason.MultiMode))",
        "new": "                                BlockInteraction(0);\n                                if(!Relog(null, out var error, RelogReason.MultiMode))",
    },
    # ============ 国服青磷水购买与传送后入屋修复（业务逻辑） ============
    # 上游已改用 Lang.FuelPurchaseConfirm 从游戏表读取青磷水文本，无需额外补丁。
    {
        "file": r"AutoRetainer\Scheduler\Tasks\TaskRecursivelyBuyFuel.cs",
        "old": '                var remaining = ignoreMax?(int)Utils.GetAmountThatCanFit(Utils.PlayerInvetories, 10155, false, out _):(C.AutoFuelPurchaseMax - playerHas);',
        "new": '                var canFit = (int)Utils.GetAmountThatCanFit(Utils.PlayerInvetories, 10155, false, out _);\n                var remaining = ignoreMax ? canFit : Math.Min(canFit, C.AutoFuelPurchaseMax - playerHas);',
    },
    {
        "file": r"AutoRetainer\Scheduler\Tasks\TaskRecursivelyBuyFuel.cs",
        "old": '                var amount = Math.Clamp(reader.Credits / 100, 1, Math.Min(99, remaining));\n                var numeric = a->GetComponentNodeById(27)->Component->GetNodeById(5)->GetAsAtkComponentListItemRenderer()->GetNodeById(5)->GetAsAtkComponentNumericInput();\n                if(numeric->Value != amount)\n                {\n                    numeric->SetValue((int)amount);\n                }',
        "new": '                var shop = new AddonMaster.FreeCompanyCreditShop(a);\n                var fuel = shop.Items.FirstOrDefault(x => x.ItemId == 10155);\n                if(fuel.ItemId != 10155 || fuel.Price == 0)\n                {\n                    PluginLog.Warning("未在部队用品商店中找到青磷水。");\n                    return true;\n                }\n                var amount = Math.Clamp((int)(reader.Credits / fuel.Price), 1, Math.Min(fuel.MaxPurchaseSize, remaining));',
    },
    {
        "file": r"AutoRetainer\Scheduler\Tasks\TaskRecursivelyBuyFuel.cs",
        "old": '                    new FreeCompanyCreditShop(a).Buy(0);',
        "new": '                    shop.Buy(10155, amount);',
    },
    {
        "file": r"AutoRetainer\Modules\Multi\TaskNeoHET.cs",
        "old": '        P.TaskManager.EnqueueTask(NeoTasks.WaitForNotOccupied(new(timeLimitMS: 10 * 60 * 1000)));\n        P.TaskManager.Enqueue(() =>',
        "new": '        P.TaskManager.EnqueueTask(NeoTasks.WaitForNotOccupied(new(timeLimitMS: 10 * 60 * 1000)));\n        P.TaskManager.Enqueue((Func<bool?>)(() => GetFcOrPrivateEntranceFromMarkers() != null || GetApartmentEntrance() != null),\n            "Wait for housing entrance to load", new(timeLimitMS: 120000, abortOnTimeout: false));\n        P.TaskManager.Enqueue(() =>',
    },
    {
        "file": r"AutoRetainer\Modules\Multi\TaskNeoHET.cs",
        "old": '                onFailure?.Invoke();\n            }\n        }, "TaskNeoHET");',
        "new": '                onFailure?.Invoke();\n            }\n            return true;\n        }, "TaskNeoHET");',
    },
    # ============ 远征与军票兑换界面 ============
    {
        "file": r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs",
        "old": '                (data.Ventures < C.UIWarningRetVentureNum, $"V: {data.Ventures}"),',
        "new": '                (data.Ventures < C.UIWarningRetVentureNum, $"探险币: {data.Ventures}"),',
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs",
        "old": '                (data.InventorySpace < C.UIWarningRetSlotNum, $"I: {data.InventorySpace}")',
        "new": '                (data.InventorySpace < C.UIWarningRetSlotNum, $"背包剩余: {data.InventorySpace}")',
    },
    {
        "file": r"AutoRetainer\Lang.cs",
        "old": "using Dalamud.Utility;\nusing ECommons.ExcelServices.Sheets;",
        "new": "using Dalamud.Utility;\nusing ECommons.ExcelServices;\nusing ECommons.ExcelServices.Sheets;",
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": '                (data.RepairKits < C.UIWarningDepRepairNum, $"R: {data.RepairKits}"),',
        "new": '                (data.RepairKits < C.UIWarningDepRepairNum, $"修理材料: {data.RepairKits}"),',
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": '                (data.Ceruleum < C.UIWarningDepTanksNum, $"C: {data.Ceruleum}"),',
        "new": '                (data.Ceruleum < C.UIWarningDepTanksNum, $"青磷水: {data.Ceruleum}"),',
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": '                (data.InventorySpace < C.UIWarningDepSlotNum, $"I: {data.InventorySpace}")];',
        "new": '                (data.InventorySpace < C.UIWarningDepSlotNum, $"背包剩余: {data.InventorySpace}")];',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\ExchangeLists.cs",
        "old": '                ImGuiEx.EnumCombo("##cat2", ref SelectedCategory2, nullName: "所有类别");',
        "new": '                ImGuiEx.EnumCombo("##cat2", ref SelectedCategory2, null, Lang.GCExchangeCategoryNames, "所有类别");',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\ExchangeLists.cs",
        "old": '                    && !x.Value.Category.ToString().Equals(getFilter2(), StringComparison.OrdinalIgnoreCase)',
        "new": '                    && !Lang.GCExchangeCategoryNames[x.Value.Category].Equals(getFilter2(), StringComparison.OrdinalIgnoreCase)',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\ExchangeLists.cs",
        "old": '            ImGuiEx.EnumCombo("##cat", ref SelectedCategory, nullName: "所有类别");',
        "new": '            ImGuiEx.EnumCombo("##cat", ref SelectedCategory, null, Lang.GCExchangeCategoryNames, "所有类别");',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\ExchangeLists.cs",
        "old": '                    && !meta.Category.ToString().Equals(getFilter(), StringComparison.OrdinalIgnoreCase)',
        "new": '                    && !Lang.GCExchangeCategoryNames[meta.Category].Equals(getFilter(), StringComparison.OrdinalIgnoreCase)',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\ExchangeLists.cs",
        "old": '                ImGuiEx.TextV($"{meta.Category}");\n                if(ImGuiEx.HoveredAndClicked()) getFilter() = meta.Category.ToString();',
        "new": '                ImGuiEx.TextV(Lang.GCExchangeCategoryNames[meta.Category]);\n                if(ImGuiEx.HoveredAndClicked()) getFilter() = Lang.GCExchangeCategoryNames[meta.Category];',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": '        if(ImGui.BeginCombo("##uplan", "解锁计划: " + (SelectedUnlockPlan?.Name ?? "not selected"), ImGuiComboFlags.HeightLarge))',
        "new": '        if(ImGui.BeginCombo("##uplan", "解锁计划：" + (SelectedUnlockPlan?.Name ?? "未选择"), ImGuiComboFlags.HeightLarge))',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": '        if(ImGui.BeginCombo("##uplan2", "航点计划: " + (VoyageUtils.GetPointPlanName(SelectedPointPlan) ?? "not selected"), ImGuiComboFlags.HeightLarge))',
        "new": '        if(ImGui.BeginCombo("##uplan2", "航点计划：" + (VoyageUtils.GetPointPlanName(SelectedPointPlan) ?? "未选择"), ImGuiComboFlags.HeightLarge))',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": '                }, title: "Save as...", fileTypes:',
        "new": '                }, title: "另存为...", fileTypes:',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": '                ImGuiEx.EnumCombo($"##hull{entry.GUID}", ref entry.Part1);',
        "new": '                ImGuiEx.EnumCombo($"##hull{entry.GUID}", ref entry.Part1, null, Lang.GetVesselPartNames<Hull>());',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": '                ImGuiEx.EnumCombo($"##stern{entry.GUID}", ref entry.Part2);',
        "new": '                ImGuiEx.EnumCombo($"##stern{entry.GUID}", ref entry.Part2, null, Lang.GetVesselPartNames<Stern>());',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": '                ImGuiEx.EnumCombo($"##bow{entry.GUID}", ref entry.Part3);',
        "new": '                ImGuiEx.EnumCombo($"##bow{entry.GUID}", ref entry.Part3, null, Lang.GetVesselPartNames<Bow>());',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": '                ImGuiEx.EnumCombo($"##bridge{entry.GUID}", ref entry.Part4);',
        "new": '                ImGuiEx.EnumCombo($"##bridge{entry.GUID}", ref entry.Part4, null, Lang.GetVesselPartNames<Bridge>());',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": '                    ImGuiEx.EnumCombo($"##unlockmode{entry.GUID}", ref entry.UnlockMode);',
        "new": '                    ImGuiEx.EnumCombo($"##unlockmode{entry.GUID}", ref entry.UnlockMode, Lang.UnlockModeNames);',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": '                        ImGuiEx.EnumCombo($"##firstSubUnlockmode{entry.GUID}", ref entry.FirstSubUnlockMode);',
        "new": '                        ImGuiEx.EnumCombo($"##firstSubUnlockmode{entry.GUID}", ref entry.FirstSubUnlockMode, Lang.UnlockModeNames);',
    },
    # ============ 词典无法安全重放的菜单与动态界面文案 ============
    {
        "file": r"AutoRetainer\Internal\ContextMenuManager.cs",
        "old": '''                        Name = new SeStringBuilder().Append(Prefix).AddText("= Item has been protected =").Build(),
''',
        "new": '''                        Name = new SeStringBuilder().Append(Prefix).AddText("= 物品已受保护 =").Build(),
''',
    },
    {
        "file": r"AutoRetainer\Internal\ContextMenuManager.cs",
        "old": 'AddUiForeground("- Remove from Quick Venture sell list", (ushort)UIColor.Orange)',
        "new": 'AddUiForeground("- 从快速探险出售清单移除", (ushort)UIColor.Orange)',
    },
    {
        "file": r"AutoRetainer\Internal\ContextMenuManager.cs",
        "old": 'AddUiForeground("+ Add to Quick Venture sell list", (ushort)UIColor.Yellow)',
        "new": 'AddUiForeground("+ 添加至快速探险出售清单", (ushort)UIColor.Yellow)',
    },
    {
        "file": r"AutoRetainer\Internal\ContextMenuManager.cs",
        "old": 'AddUiForeground("- Remove from Unconditional sell list", (ushort)UIColor.Orange)',
        "new": 'AddUiForeground("- 从无条件出售清单移除", (ushort)UIColor.Orange)',
    },
    {
        "file": r"AutoRetainer\Internal\ContextMenuManager.cs",
        "old": 'AddUiForeground("+ Add to Unconditional sell list", (ushort)UIColor.Yellow)',
        "new": 'AddUiForeground("+ 添加至无条件出售清单", (ushort)UIColor.Yellow)',
    },
    {
        "file": r"AutoRetainer\Internal\ContextMenuManager.cs",
        "old": '''                            Name = new SeStringBuilder().Append(Prefix).AddUiForeground("- Remove from Discard list", (ushort)UIColor.Orange).Build(),
''',
        "new": '''                            Name = new SeStringBuilder().Append(Prefix).AddUiForeground("- 从丢弃清单移除", (ushort)UIColor.Orange).Build(),
''',
    },
    {
        "file": r"AutoRetainer\Internal\ContextMenuManager.cs",
        "old": '''                            Name = new SeStringBuilder().Append(Prefix).AddUiForeground("+ Add to Discard list", (ushort)UIColor.Yellow).Build(),
''',
        "new": '''                            Name = new SeStringBuilder().Append(Prefix).AddUiForeground("+ 添加至丢弃清单", (ushort)UIColor.Yellow).Build(),
''',
    },
    {
        "file": r"AutoRetainer\Internal\ContextMenuManager.cs",
        "old": '''                        Name = new SeStringBuilder().Append(Prefix).AddText("Protect item from auto actions").Build(),
''',
        "new": '''                        Name = new SeStringBuilder().Append(Prefix).AddText("保护物品，不执行自动操作").Build(),
''',
    },
    {
        "file": r"AutoRetainer\UI\Overlays\AutoGCHandinOverlay.cs",
        "old": '            ImGuiEx.Text(GradientColor.Get(ImGuiColors.DalamudRed, ImGuiColors.DalamudYellow), $"可使用军票提高buff");',
        "new": '            ImGuiEx.Text(GradientColor.Get(ImGuiColors.DalamudRed, ImGuiColors.DalamudYellow), $"可使用军票加成票券");',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\AdvancedEntries\CharacterSync.cs",
        "old": '            if(ImGuiEx.BeginDefaultTable(["Name", "##control"]))',
        "new": '            if(ImGuiEx.BeginDefaultTable(["名称", "##control"]))',
    },
    # ============ Lang.cs ============
    {
        "file": r"AutoRetainer\Lang.cs",
        "old": '''        { UnlockMode.MultiSelect, "Pick max amount of destinations" },
        { UnlockMode.SpamOne, "Spam one destination" },
        { UnlockMode.WhileLevelling, "Include one unlock destination while levelling" },''',
        "new": '''        { UnlockMode.MultiSelect, "选择最大数量的目的地" },
        { UnlockMode.SpamOne, "反复部署单个目的地" },
        { UnlockMode.WhileLevelling, "升级期间包含一个解锁目的地" },''',
    },
    {
        "file": r"AutoRetainer\Lang.cs",
        "old": "    internal static readonly (string Normal, string GameFont) Digits =",
        "new": load_enum_dicts() + "    internal static readonly (string Normal, string GameFont) Digits =",
        "idempotent_marker": "internal static readonly ReadOnlyDictionary<GCExchangeCategoryTab, string> GCExchangeCategoryNames",
    },
    # ============ ExpertTab.cs：行为设置下拉 ============
    {
        "file": r"AutoRetainer\UI\NeoUI\AdvancedEntries\ExpertTab.cs",
        "old": '.EnumComboFullWidth(null, "存取雇员铃铛时若无可用探险任务的动作：", () => ref C.OpenBellBehaviorNoVentures)',
        "new": '.EnumComboFullWidth(null, "存取雇员铃铛时若无可用探险任务的动作：", () => ref C.OpenBellBehaviorNoVentures, null, Lang.OpenBellBehaviorNames)',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\AdvancedEntries\ExpertTab.cs",
        "old": '.EnumComboFullWidth(null, "存取雇员铃铛时若有可用探险任务的动作：", () => ref C.OpenBellBehaviorWithVentures)',
        "new": '.EnumComboFullWidth(null, "存取雇员铃铛时若有可用探险任务的动作：", () => ref C.OpenBellBehaviorWithVentures, null, Lang.OpenBellBehaviorNames)',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\AdvancedEntries\ExpertTab.cs",
        "old": '.EnumComboFullWidth(null, "存取铃铛后任务完成的行为：", () => ref C.TaskCompletedBehaviorAccess)',
        "new": '.EnumComboFullWidth(null, "存取铃铛后任务完成的行为：", () => ref C.TaskCompletedBehaviorAccess, null, Lang.TaskCompletedBehaviorNames)',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\AdvancedEntries\ExpertTab.cs",
        "old": '.EnumComboFullWidth(null, "手动启用后任务完成的行为：", () => ref C.TaskCompletedBehaviorManual)',
        "new": '.EnumComboFullWidth(null, "手动启用后任务完成的行为：", () => ref C.TaskCompletedBehaviorManual, null, Lang.TaskCompletedBehaviorNames)',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\AdvancedEntries\ExpertTab.cs",
        "old": '.EnumComboFullWidth(null, "插件运作期间任务完成的行为：", () => ref C.TaskCompletedBehaviorAuto)',
        "new": '.EnumComboFullWidth(null, "插件运作期间任务完成的行为：", () => ref C.TaskCompletedBehaviorAuto, null, Lang.TaskCompletedBehaviorNames)',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\AdvancedEntries\ExpertTab.cs",
        "old": '            if(ImGuiEx.EnumCombo(text, ref C.CutsceneSkipMode))',
        "new": '            if(ImGuiEx.EnumCombo(text, ref C.CutsceneSkipMode, null, Lang.CutsceneSkipModeNames))',
    },
    # ============ VenturePlanner.cs ============
    {
        "file": r"AutoRetainer\UI\Windows\VenturePlanner.cs",
        "old": '                    ImGuiEx.EnumCombo("##cBeh", ref adata.VenturePlan.PlanCompleteBehavior);',
        "new": '                    ImGuiEx.EnumCombo("##cBeh", ref adata.VenturePlan.PlanCompleteBehavior, null, Lang.PlanCompleteBehaviorNames);',
    },
    {
        "file": r"AutoRetainer\UI\Windows\VenturePlanner.cs",
        "old": '                    ImGuiEx.EnumCombo("##unavail", ref C.UnavailableVentureDisplay);',
        "new": '                    ImGuiEx.EnumCombo("##unavail", ref C.UnavailableVentureDisplay, null, Lang.UnavailableVentureDisplayNames);',
    },
    # ============ DeployablesTab.cs ============
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": '        ImGuiEx.EnumCombo("##behavior", ref MassBehavior);',
        "new": '        ImGuiEx.EnumCombo("##behavior", ref MassBehavior, null, Lang.VesselBehaviorNames);',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": '                ImGuiEx.EnumCombo($"##behavior{entry.GUID}", ref entry.VesselBehavior);',
        "new": '                ImGuiEx.EnumCombo($"##behavior{entry.GUID}", ref entry.VesselBehavior, null, Lang.VesselBehaviorNames);',
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": '                    ImGuiEx.EnumCombo($"##firstSubBehavior{entry.GUID}", ref entry.FirstSubVesselBehavior);',
        "new": '                    ImGuiEx.EnumCombo($"##firstSubBehavior{entry.GUID}", ref entry.FirstSubVesselBehavior, null, Lang.VesselBehaviorNames);',
    },
    # ============ WorkshopUI.cs ============
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": '            ImGuiEx.EnumCombo("##vbeh", ref adata.VesselBehavior);',
        "new": '            ImGuiEx.EnumCombo("##vbeh", ref adata.VesselBehavior, null, Lang.VesselBehaviorNames);',
    },
    # ============ AutoGCHandinOverlay.cs ============
    {
        "file": r"AutoRetainer\UI\Overlays\AutoGCHandinOverlay.cs",
        "old": '            ImGuiEx.EnumCombo("##mode", ref d.GCDeliveryType);',
        "new": '            ImGuiEx.EnumCombo("##mode", ref d.GCDeliveryType, null, Lang.GCDeliveryTypeNames);',
    },
    # ============ GCCharacterConfiguration.cs ============
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\GCCharacterConfiguration.cs",
        "old": '                ImGuiEx.EnumCombo("##deliveryMode", ref characterData.GCDeliveryType);',
        "new": '                ImGuiEx.EnumCombo("##deliveryMode", ref characterData.GCDeliveryType, null, Lang.GCDeliveryTypeNames);',
    },
    # ============ CharaConfig.cs ============
    {
        "file": r"AutoRetainer\UI\MainWindow\MultiModeTab\CharaConfig.cs",
        "old": '                    ImGuiEx.EnumCombo("##gcHandin", ref data.GCDeliveryType);',
        "new": '                    ImGuiEx.EnumCombo("##gcHandin", ref data.GCDeliveryType, null, Lang.GCDeliveryTypeNames);',
    },
    # ============ AutoRetainerWindow.cs：多角色模式类型 + 会话过期 ============
    {
        "file": r"AutoRetainer\UI\MainWindow\AutoRetainerWindow.cs",
        "old": '                ImGuiEx.EnumCombo("##mode", ref C.MultiModeType);',
        "new": '                ImGuiEx.EnumCombo("##mode", ref C.MultiModeType, null, Lang.MultiModeTypeNames);',
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\AutoRetainerWindow.cs",
        "old": '                return $"Session expires in {time.Days} day{(time.Days == 1 ? "" : "s")}" + (time.Hours > 0 ? $" {time.Hours} hours" : "");',
        "new": '                return $"会话将在 {time.Days} 天后过期" + (time.Hours > 0 ? $"（还有 {time.Hours} 小时）" : "");',
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\AutoRetainerWindow.cs",
        "old": '                    return $"Session expires in {time.Hours} hours";',
        "new": '                    return $"会话将在 {time.Hours} 小时后过期";',
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\AutoRetainerWindow.cs",
        "old": '                    return $"Session expires in less than an hour";',
        "new": '                    return $"会话将在不到一小时后过期";',
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\AutoRetainerWindow.cs",
        "old": '            return "Session expired";',
        "new": '            return "会话已过期";',
    },
    # ============ LoginOverlay.cs：服务账号 ============
    {
        "file": r"AutoRetainer\UI\Overlays\LoginOverlay.cs",
        "old": 'names: userServiceAccounts.ToDictionary(x => x, x => x == -1 ? "All service accounts" : $"Service account {x + 1}"))',
        "new": 'names: userServiceAccounts.ToDictionary(x => x, x => x == -1 ? "所有服务账号" : $"服务账号 {x + 1}"))',
    },
    # ============ AutoRetainer.cs：/autoretainer 命令帮助 ============
    {
        "file": r"AutoRetainer\AutoRetainer.cs",
        "old": '''        EzCmd.Add("/autoretainer", CommandHandler, \"\"\"
            Open plugin interface
            /ays - alias for /autoretainer
            /autoretainer e|enable → Enable plugin
            /autoretainer d|disable - Disable plugin
            /autoretainer t|toggle - toggle plugin
            /autoretainer m|multi - toggle MultiMode
            /autoretainer relog Character Name@WorldName - relog to the targeted character if configured
            /autoretainer b|browser - open venture browser
            /autoretainer expert - toggle expert settings
            /autoretainer debug - toggle debug menu and verbose output
            /autoretainer shutdown <hours> [minutes] [seconds] - schedule a game shutdown in this amount of time
            /autoretainer itemsell - begin selling items to NPC or retainer if possible
            /autoretainer het - enter nearby own house or apartment if possible
            /autoretainer reset - reset all pending tasks
            /autoretainer deliver - deliver expert delivery items
            /autoretainer armoire - deliver all eligible items into armoire
            /autoretainer dresser - deliver all eligible items into glamour dresser (requires Glamour Log plugin)
            \"\"\");''',
        "new": '''        EzCmd.Add("/autoretainer", CommandHandler, \"\"\"
            打开插件界面
            /ays - /autoretainer 的别名
            /autoretainer e|enable - 启用插件
            /autoretainer d|disable - 禁用插件
            /autoretainer t|toggle - 开关插件
            /autoretainer m|multi - 开关多角色模式
            /autoretainer relog 角色名@服务器名 - 重新登录到目标角色（如已配置）
            /autoretainer b|browser - 打开探险委托浏览器
            /autoretainer expert - 开关专家设置
            /autoretainer debug - 开关调试菜单与详细输出
            /autoretainer shutdown <小时> [分钟] [秒] - 计划在此时间后关闭游戏
            /autoretainer itemsell - 开始向 NPC 或雇员出售物品（如可能）
            /autoretainer het - 进入附近自己的房屋或公寓（如可能）
            /autoretainer reset - 重置所有待处理任务
            /autoretainer deliver - 交付专家交付物品
            /autoretainer armoire - 将所有符合条件的物品放入置衣柜
            /autoretainer dresser - 将所有符合条件的物品放入投影柜（需要 Glamour Log 插件）
            \"\"\");''',
    },
    # ============ AutoRetainer.json 清单 ============
    {
        "file": r"AutoRetainer\AutoRetainer.json",
        "old": '''  "Name": "AutoRetainer",
  "InternalName": "AutoRetainer",
  "Punchline": "Collect and assign ventures to your retainers from the comfort of your bed.",
  "Description": "Collect and assign ventures to your retainers from the comfort of your bed.",''',
        "new": '''  "Name": "AutoRetainer (自动雇员)",
  "InternalName": "AutoRetainer",
  "Punchline": "躺在床上就能收取并指派你的雇员冒险委托。",
  "Description": "躺在床上就能收取并指派你的雇员冒险委托。\\n\\n主要功能：\\n\\t- 一键指派/重新指派雇员冒险委托，自动处理繁琐的确认弹窗\\n\\t- 一键部署远征探险（飞空艇/潜水艇）\\n\\t- 创建出售列表，自动清理垃圾物品\\n\\t- 创建存放列表，将贵重物品存入雇员以节省背包空间",''',
        "idempotent_marker": '"Name": "AutoRetainer (自动雇员)"',
    },
    # ============ GCContinuation.cs：修复军票换探险币每次只买 1 个 ============
    # 原实现：打开货币兑换弹窗（默认数量 1），再靠硬编码 UI 节点索引
    # （GrandCompanyExchange.NodeList[52] 读军票数 / ShopExchangeCurrencyDialog.NodeList[8] 写数量）
    # 改弹窗数字。节点错位时该步静默超时跳过（abortOnTimeout:false），按默认值 1 兑换。
    # 修复：学 Deliveroo 把数量直接放进回调第 3 个参数、第 6 参传 false 跳过弹窗，不再依赖节点索引。
    {
        "file": r"AutoRetainer\Modules\GcHandin\GCContinuation.cs",
        "old": "Callback.Fire(addon, true, 0, i, 1, Callback.ZeroAtkValue, canPurchase, itemInfo.OpenCurrencyExchange, itemInfo.ItemID, itemInfo.IconID, itemInfo.Seals);",
        "new": "Callback.Fire(addon, true, 0, i, (int)amount, Callback.ZeroAtkValue, canPurchase, false, Callback.ZeroAtkValue, Callback.ZeroAtkValue, Callback.ZeroAtkValue);",
    },
    {
        "file": r"AutoRetainer\Modules\GcHandin\GCContinuation.cs",
        "old": '''        List<TaskManagerTask> tasks = [];
        if(listing.ItemID == VentureItem)
        {
            tasks.Add(new(() => SetVenturesExchangeAmount((int)itemCount), conf));
            tasks.Add(new(SelectExchange, conf));
        }
        tasks.Add(new(ConfirmExchange, conf));''',
        "new": '''        List<TaskManagerTask> tasks = [];
        // CN patch: 探险币兑换不再经由货币弹窗（数量已在回调中直接传入）
        tasks.Add(new(ConfirmExchange, conf));''',
    },
    {
        "file": r"AutoRetainer\Modules\GcHandin\AutoGCHandin.cs",
        "old": "    internal static bool Operation = false;",
        "new": "    internal static bool Operation = false;\n    private static long HandinDelayUntil;\n    private static uint HandinDelayItem;\n\n    private static bool InvokeHandinWithDelay(AtkUnitBase* addon, int which, uint itemId)\n    {\n        if(HandinDelayItem != itemId)\n        {\n            HandinDelayItem = itemId;\n            HandinDelayUntil = Environment.TickCount64 + GetRandomDelayMilliseconds(C.GCHandinDelayMinSeconds, C.GCHandinDelayMaxSeconds);\n        }\n        if(Environment.TickCount64 < HandinDelayUntil) return false;\n        HandinDelayItem = 0;\n        InvokeHandin(addon, which);\n        return true;\n    }\n\n    internal static long GetRandomDelayMilliseconds(float minimumSeconds, float maximumSeconds)\n    {\n        var minimumCentiseconds = ToCentiseconds(minimumSeconds);\n        var maximumCentiseconds = Math.Clamp(ToCentiseconds(maximumSeconds), minimumCentiseconds, 360000);\n        return Random.Shared.NextInt64(minimumCentiseconds, maximumCentiseconds + 1) * 10L;\n    }\n\n    private static int ToCentiseconds(float seconds)\n    {\n        if(!float.IsFinite(seconds)) return 0;\n        return (int)MathF.Round(Math.Clamp(seconds, 0f, 3600f) * 100f, MidpointRounding.AwayFromZero);\n    }",
    },
    {
        "file": r"AutoRetainer\Modules\GcHandin\AutoGCHandin.cs",
        "old": "                                    InvokeHandin(addon, nextItem.Value.Index);",
        "new": "                                    InvokeHandinWithDelay(addon, nextItem.Value.Index, nextItem.Value.ItemID);",
    },
    {
        "file": r"AutoRetainer\Modules\GcHandin\AutoGCHandin.cs",
        "old": "    internal static void Tick()\n    {",
        "new": "    internal static void Tick()\n    {\n        if(!Operation) HandinDelayItem = 0;",
    },
    {
        "file": r"AutoRetainer\Modules\GcHandin\GCContinuation.cs",
        "old": "        P.TaskManager.Enqueue(GCContinuation.InteractWithShop);\n        P.TaskManager.Enqueue(BeginNewPurchase);",
        "new": "        P.TaskManager.Enqueue(GCContinuation.InteractWithShop);\n        P.TaskManager.Enqueue(() => GCContinuation.ExchangeEntryDelayReady());\n        P.TaskManager.Enqueue(BeginNewPurchase);",
    },
    {
        "file": r"AutoRetainer\Modules\GcHandin\GCContinuation.cs",
        "old": "    public static bool PurchaseItem(this GCExchangeItem item)",
        "new": "    private static long ExchangeDelayUntil;\n    private static uint ExchangeDelayItem;\n    private static long ExchangeEntryDelayUntil;\n    private static bool ExchangeEntryDelayPending;\n\n    private static bool ExchangeDelayReady(uint itemId)\n    {\n        if(ExchangeDelayItem != itemId)\n        {\n            ExchangeDelayItem = itemId;\n            ExchangeDelayUntil = Environment.TickCount64 + AutoGCHandin.GetRandomDelayMilliseconds(C.GCExchangeDelayMinSeconds, C.GCExchangeDelayMaxSeconds);\n        }\n        if(Environment.TickCount64 < ExchangeDelayUntil) return false;\n        ExchangeDelayItem = 0;\n        return true;\n    }\n\n    private static bool ExchangeEntryDelayReady()\n    {\n        if(!ExchangeEntryDelayPending)\n        {\n            ExchangeEntryDelayPending = true;\n            ExchangeEntryDelayUntil = Environment.TickCount64 + AutoGCHandin.GetRandomDelayMilliseconds(C.GCExchangeDelayMinSeconds, C.GCExchangeDelayMaxSeconds);\n        }\n        if(Environment.TickCount64 < ExchangeEntryDelayUntil) return false;\n        ExchangeEntryDelayPending = false;\n        return true;\n    }\n\n    public static bool PurchaseItem(this GCExchangeItem item)",
    },
    {
        "file": r"AutoRetainer\Modules\GcHandin\GCContinuation.cs",
        "old": "        var amount = item.GetAmountThatCanBePurchased();",
        "new": "        var amount = item.GetAmountThatCanBePurchased();\n        if(item.ItemID == VentureItem && !ExchangeDelayReady(item.ItemID)) return false;",
    },
    # ============ randomized GC delay configuration ============
    {
        "file": r"AutoRetainer\PluginData\Config.cs",
        "old": "    public int FullAutoGCDeliveryDeliverOnVentureLessThan = 50;\n    public bool FullAutoGCDeliveryDeliverOnCeruleumExhaust = false;\n    public int FullAutoGCDeliveryDeliverOnCeruleumLessThan = 400;\n    public int FullAutoGCDeliveryDeliverOnFcPointsLessThan = 5000;\n    public bool FullAutoGCDeliveryBuyBuffFCAction = false;\n    public bool VendorItemAfterVoyage = false;",
        "new": "    public int FullAutoGCDeliveryDeliverOnVentureLessThan = 50;\n    public bool FullAutoGCDeliveryDeliverOnCeruleumExhaust = false;\n    public int FullAutoGCDeliveryDeliverOnCeruleumLessThan = 400;\n    public int FullAutoGCDeliveryDeliverOnFcPointsLessThan = 5000;\n    public float GCHandinDelayMinSeconds = 0;\n    public float GCHandinDelayMaxSeconds = 0;\n    public float GCExchangeDelayMinSeconds = 0;\n    public float GCExchangeDelayMaxSeconds = 0;\n    public bool FullAutoGCDeliveryBuyBuffFCAction = false;\n    public bool VendorItemAfterVoyage = false;",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\GeneralSettings.cs",
        "old": "        .Checkbox(\"启用自动筹备交换\", () => ref C.AutoGCContinuation)",
        "new": "        .Checkbox(\"启用自动筹备交换\", () => ref C.AutoGCContinuation)\n        .Widget(() =>\n        {\n            ImGuiEx.TextWrapped(\"提交装备与兑换探险币的额外随机延迟（单位：秒，保留两位小数；最小值和最大值均为 0 表示不延迟）\");\n            ImGui.SetNextItemWidth(120f);\n            ImGui.InputFloat(\"提交装备延迟最小值\", ref C.GCHandinDelayMinSeconds, 0.01f, 0.10f, \"%.2f\");\n            ImGui.SetNextItemWidth(120f);\n            ImGui.InputFloat(\"提交装备延迟最大值\", ref C.GCHandinDelayMaxSeconds, 0.01f, 0.10f, \"%.2f\");\n            ImGui.SetNextItemWidth(120f);\n            ImGui.InputFloat(\"兑换探险币延迟最小值\", ref C.GCExchangeDelayMinSeconds, 0.01f, 0.10f, \"%.2f\");\n            ImGui.SetNextItemWidth(120f);\n            ImGui.InputFloat(\"兑换探险币延迟最大值\", ref C.GCExchangeDelayMaxSeconds, 0.01f, 0.10f, \"%.2f\");\n            C.GCHandinDelayMinSeconds = NormalizeDelay(C.GCHandinDelayMinSeconds);\n            C.GCHandinDelayMaxSeconds = Math.Max(C.GCHandinDelayMinSeconds, NormalizeDelay(C.GCHandinDelayMaxSeconds));\n            C.GCExchangeDelayMinSeconds = NormalizeDelay(C.GCExchangeDelayMinSeconds);\n            C.GCExchangeDelayMaxSeconds = Math.Max(C.GCExchangeDelayMinSeconds, NormalizeDelay(C.GCExchangeDelayMaxSeconds));\n        })",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\GeneralSettings.cs",
        "old": "        ;\n}",
        "new": "        ;\n\n    private static float NormalizeDelay(float seconds)\n    {\n        if(!float.IsFinite(seconds)) return 0f;\n        return Math.Clamp(MathF.Round(seconds, 2, MidpointRounding.AwayFromZero), 0f, 3600f);\n    }\n}",
    },
    # ============ localization audit: dynamic and table UI text ============
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\GeneralSettings.cs",
        "old": "            启用专家交付续传后:\n            - 插件将自动消耗可用的军票，从配置的兑换列表中购买物品。\n            - 如果兑换列表为空，将只购买冒险委托。\n            - 请确保 \"Delivery Mode\" 未设置为 \"Disabled\" 在 \"Character Configuration\" 部分中。",
        "new": "            启用筹备稀有品后续兑换后：\n            - 插件将自动消耗可用的军票，从配置的兑换列表中购买物品。\n            - 如果兑换列表为空，将只购买探险币。\n            - 请确保“角色配置”中的“交付模式”未设为“禁用”。",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\GeneralSettings.cs",
        "old": "        - 启用传送的角色将在多角色模式下自动交付专家交付物品，并根据兑换计划购买物品（如果其军衔足够）。",
        "new": "        - 启用传送的角色将在多角色模式下自动筹备稀有品，并在军衔满足条件时按兑换计划购买物品。",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\GeneralSettings.cs",
        "old": "                var cnt = C.OfflineData.Count(x => x.NoItemBuffUse);\n                ImGuiEx.Text($\"{(cnt > 0 ? $\"{cnt} character(s) are excluded from buff item usage. \" : \"\")} Navigate to \\\"Functions, Exclusions, Order\\\" section to exclude a character.\");",
        "new": "                var cnt = C.OfflineData.Count(x => x.NoItemBuffUse);\n                ImGuiEx.Text($\"{(cnt > 0 ? $\"已排除 {cnt} 个角色使用军票加成票券。\" : \"\")}可在“功能、排除与排序”区块中排除角色。\");",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\GeneralSettings.cs",
        "old": "                    var cnt = C.OfflineData.Count(x => x.NoFcBuffUse);\n                    ImGuiEx.Text($\"{(cnt > 0 ? $\"{cnt} character(s) are excluded from buff item usage. \" : \"\")} Navigate to \\\"Functions, Exclusions, Order\\\" section to exclude a character.\");",
        "new": "                    var cnt = C.OfflineData.Count(x => x.NoFcBuffUse);\n                    ImGuiEx.Text($\"{(cnt > 0 ? $\"已排除 {cnt} 个角色使用部队增益。\" : \"\")}可在“功能、排除与排序”区域中排除角色。\");",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\GeneralSettings.cs",
        "old": "                    var cnt = C.OfflineData.Count(x => x.DisallowedFromBuffPurchase);\n                    ImGuiEx.Text($\"{(cnt > 0 ? $\"{cnt} character(s) are excluded from buff item purchase. \" : \"\")} Navigate to \\\"Functions, Exclusions, Order\\\" section to exclude a character.\");",
        "new": "                    var cnt = C.OfflineData.Count(x => x.DisallowedFromBuffPurchase);\n                    ImGuiEx.Text($\"{(cnt > 0 ? $\"已排除 {cnt} 个角色购买部队增益。\" : \"\")}可在“功能、排除与排序”区域中排除角色。\");",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeDeployables.cs",
        "old": "启用后，AutoRetainer 将等待所有远征探险返回后才登录该角色。如果你因其他原因已登录，它仍会重新派遣已完成的潜水艇——除非全局设置 \"Wait even when already logged in\" 也已开启。",
        "new": "启用后，AutoRetainer 将等待所有远征探险返回后才登录该角色。如果你因其他原因已登录，它仍会重新派遣已完成的潜水艇，除非全局设置“即使已登录也等待”也已开启。",
        "idempotent_marker": "启用后，AutoRetainer 会等待所有远航探索返回后再登录该角色。",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeDeployables.cs",
        "old": "改变 \"Wait for Voyage Completion\"（全局和按角色）的行为，使 AutoRetainer 在已登录时不再单独重新派遣潜水艇。相反，它会等待所有潜水艇返回后再采取行动。",
        "new": "改变“等待航程完成”（全局和按角色）的行为，使 AutoRetainer 在已登录时不再单独重新派遣潜水艇。相反，它会等待所有潜水艇返回后再采取行动。",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeDeployables.cs",
        "old": "如果等待其他远征探险返回的时间将超过此分钟数，AutoRetainer 将忽略 \"Wait for Voyage Completion\" 和 \"Wait even when already logged in\" 设置。",
        "new": "如果等待其他远征探险返回的时间将超过此分钟数，AutoRetainer 将忽略“等待航程完成”和“即使已登录也等待”设置。",
        "idempotent_marker": "如果等待其他远航探索返回所需的时间超过此值",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeDeployables.cs",
        "old": "                Currently: {(Utils.CanShutdownForSubs() ? \"Can shutdown\" : \"Can NOT shutdown\")}\n                Remaining for force shutdown: {EzThrottler.GetRemainingTime(\"ForceShutdownForSubs\")}",
        "new": "                当前状态：{(Utils.CanShutdownForSubs() ? \"可关闭游戏\" : \"暂不可关闭游戏\")}\n                强制关闭剩余时间：{EzThrottler.GetRemainingTime(\"ForceShutdownForSubs\")}",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": "                ImGuiEx.Text($\"Rank {x.MinRank}-{x.MaxRank}, {(x.ConfigurationsInvert ? \"NOT \" : \"\")} {x.Configurations.Print()}\");\n                if(ImGuiEx.HoveredAndClicked(\"Ctrl+click to delete\", default, true))",
        "new": "                ImGuiEx.Text($\"等级 {x.MinRank}-{x.MaxRank}，{(x.ConfigurationsInvert ? \"非\" : \"\")} {x.Configurations.Print()}\");\n                if(ImGuiEx.HoveredAndClicked(\"按住 Ctrl 单击删除\", default, true))",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeLockout.cs",
        "old": "        ImGuiEx.TextV(\"For\");\n        ImGui.SameLine();\n        ImGui.SetNextItemWidth(150f);\n        ImGui.InputInt(\"小时内...\", ref Num.ValidateRange(1, 10000));",
        "new": "        ImGuiEx.TextV(\"在\");\n        ImGui.SameLine();\n        ImGui.SetNextItemWidth(150f);\n        ImGui.InputInt(\"小时内\", ref Num.ValidateRange(1, 10000));",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeLockout.cs",
        "old": "            if(ImGuiEx.IconButtonWithText(FontAwesomeIcon.Lock, $\"...do not log into {x} region\"))",
        "new": "            if(ImGuiEx.IconButtonWithText(FontAwesomeIcon.Lock, $\"不登录 {x} 区域\"))",
    },
    {
        "file": r"AutoRetainer\UI\Windows\SubmarineUnlockPlanUI.cs",
        "old": "    internal string SelectedPlanName => VoyageUtils.GetSubmarineUnlockPlanByGuid(SelectedPlanGuid)?.Name ?? \"No or unknown plan selected\";",
        "new": "    internal string SelectedPlanName => VoyageUtils.GetSubmarineUnlockPlanByGuid(SelectedPlanGuid)?.Name ?? \"未选择计划或计划不存在\";",
    },
    {
        "file": r"AutoRetainer\UI\Windows\SubmarineUnlockPlanUI.cs",
        "old": "    public static readonly string DrawButtonText = \"Open Submarine Unlock Plan Editor\";",
        "new": "    public static readonly string DrawButtonText = \"打开潜水艇解锁计划编辑器\";",
    },
    {
        "file": r"AutoRetainer\UI\Windows\SubmarineUnlockPlanUI.cs",
        "old": "                x.Name = $\"Plan {x.GUID}\";",
        "new": "                x.Name = $\"计划 {x.GUID}\";",
    },
    {
        "file": r"AutoRetainer\UI\Windows\SubmarineUnlockPlanUI.cs",
        "old": "                    Svc.Chat.Print($\"Here is the list of all points that can be unlocked. Whenever a plugin needs to select something to unlock, a first available destination will be chosen from this list. Please note that you can NOT simply specify end point of unlocking, you need to select ALL destinations on your way.\");",
        "new": "                    Svc.Chat.Print(\"以下列出所有可解锁地点。插件需要选择解锁目标时，会从此列表中选择第一个可用目的地。请注意，不能只指定最终解锁地点，必须选择沿途所有需要经过的目的地。\");",
    },
    {
        "file": r"AutoRetainer\UI\Windows\SubmarineUnlockPlanUI.cs",
        "old": "                ImGui.Checkbox($\"Unlock submarine slots. Current slots: {GetNumUnlockedSubs()?.ToString() ?? \"Unknown\"}/4\", ref SelectedPlan.UnlockSubs);",
        "new": "                ImGui.Checkbox($\"解锁潜水艇栏位。当前栏位：{GetNumUnlockedSubs()?.ToString() ?? \"未知\"}/4\", ref SelectedPlan.UnlockSubs);",
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": "                var text = Environment.TickCount64 % 2000 > 1000 ? \"解锁所有地点\" : \"未选择计划或计划不存在\";\n                if(ImGui.BeginCombo(\"##uplan\", (currentPlan?.Name ?? text) + (isDefault ? \" (default)\" : \"\"), ImGuiComboFlags.HeightLarge))",
        "new": "                var text = Environment.TickCount64 % 2000 > 1000 ? \"解锁所有地点\" : \"未选择计划或计划不存在\";\n                if(ImGui.BeginCombo(\"##uplan\", (currentPlan?.Name ?? text) + (isDefault ? \"（默认）\" : \"\"), ImGuiComboFlags.HeightLarge))",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\ExchangeLists.cs",
        "old": "        if(ImGuiEx.BeginDefaultTable(\"GCDeliveryList\", [\"##dragDrop\", \"~Item\", \"GC\", \"Lv\", \"Price\", \"类别\", \"Keep\", \"One-Time\", \"##controls\"]))",
        "new": "        if(ImGuiEx.BeginDefaultTable(\"GCDeliveryList\", [\"##dragDrop\", \"~物品\", \"军票\", \"等级\", \"价格\", \"类别\", \"保留数量\", \"单次数量\", \"##controls\"]))",
    },
    {
        "file": r"AutoRetainer\UI\Statistics\FcDataManager.cs",
        "old": "            ImGui.TableSetupColumn($\"Name\", ImGuiTableColumnFlags.WidthStretch);\n            ImGui.TableSetupColumn($\"Characters\");\n            ImGui.TableSetupColumn($\"Gil\");\n            ImGui.TableSetupColumn($\"FC points\");",
        "new": "            ImGui.TableSetupColumn(\"名称\", ImGuiTableColumnFlags.WidthStretch);\n            ImGui.TableSetupColumn(\"角色\");\n            ImGui.TableSetupColumn(\"金币\");\n            ImGui.TableSetupColumn(\"部队储备\");",
    },
    {
        "file": r"AutoRetainer\UI\Statistics\FcDataManager.cs",
        "old": "                ImGuiEx.TextV(C.NoNames ? $\"Free company {++i}\" : x.Value.Name);",
        "new": "                ImGuiEx.TextV(C.NoNames ? $\"部队 {++i}\" : x.Value.Name);",
    },
    {
        "file": r"AutoRetainer\UI\Statistics\FcDataManager.cs",
        "old": "            if(diff < 1000L * 60) return \"just now\";\n            if(diff < 1000L * 60 * 60) return $\"{(int)(diff / 1000 / 60)} minute(s) ago\";\n            if(diff < 1000L * 60 * 60 * 60) return $\"{(int)(diff / 1000 / 60 / 60)} hour(s) ago\";\n            return $\"{(int)(diff / 1000 / 60 / 60 / 24)} day(s) ago\";",
        "new": "            if(diff < 1000L * 60) return \"刚刚\";\n            if(diff < 1000L * 60 * 60) return $\"{(int)(diff / 1000 / 60)} 分钟前\";\n            if(diff < 1000L * 60 * 60 * 24) return $\"{(int)(diff / 1000 / 60 / 60)} 小时前\";\n            return $\"{(int)(diff / 1000 / 60 / 60 / 24)} 天前\";",
    },
    {
        "file": r"AutoRetainer\UI\Statistics\VentureStatsManager.cs",
        "old": "                if(ImGui.CollapsingHeader($\"{Censor.Character(cData.Key)} | Total Ventures: {CharTotal.GetSafe(cData.Key)}###chara{cData.Key}\"))",
        "new": "                if(ImGui.CollapsingHeader($\"{Censor.Character(cData.Key)} | 探险委托总次数：{CharTotal.GetSafe(cData.Key)}###chara{cData.Key}\"))",
    },
    {
        "file": r"AutoRetainer\UI\Statistics\VentureStatsManager.cs",
        "old": "                    if(ImGui.CollapsingHeader($\"{Censor.Retainer(x.Key)} | Ventures: {num}###{cData.Key}ret{x.Key}\"))",
        "new": "                    if(ImGui.CollapsingHeader($\"{Censor.Retainer(x.Key)} | 探险委托次数：{num}###{cData.Key}ret{x.Key}\"))",
    },
    # ============ 潜水艇列表图标说明与国服航点名称 ============
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": "            ImGuiEx.IconButton(Lang.IconAnchor);",
        "new": "            DrawBehaviorIcon(Lang.IconAnchor, \"仅结算：收取航行结果后不再派遣\");",
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": "            ImGuiEx.IconButton(Lang.IconResend);",
        "new": "            DrawBehaviorIcon(Lang.IconResend, \"重新派遣：沿用上一条航线再次出航\");",
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": "            ImGuiEx.IconButton(Lang.IconLevelup);",
        "new": "            DrawBehaviorIcon(Lang.IconLevelup, \"升级：自动选择经验收益较高的航线\");",
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": "            ImGuiEx.IconButton(Lang.IconUnlock);",
        "new": "            DrawBehaviorIcon(Lang.IconUnlock, \"解锁：按照潜水艇解锁计划派遣\");",
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": "                ImGuiEx.IconButton(Lang.IconLevelup);",
        "new": "                DrawBehaviorIcon(Lang.IconLevelup, \"升级并解锁：升级期间加入一个可解锁航点\", \"unlock-level\");",
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": "                ImGuiEx.IconButton(Lang.IconRepeat);",
        "new": "                DrawBehaviorIcon(Lang.IconRepeat, \"单点解锁：反复派遣至一个解锁航点\", \"unlock-repeat\");",
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": "                ImGuiEx.IconButton(Lang.IconPath);",
        "new": "                DrawBehaviorIcon(Lang.IconPath, \"多点解锁：单次选择最多五个解锁航点\", \"unlock-path\");",
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": "                ImGuiEx.IconButton(Lang.IconWarning);",
        "new": "                DrawBehaviorIcon(Lang.IconWarning, \"解锁模式无效，请打开潜水艇设置检查\", \"unlock-warning\");",
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": "            ImGuiEx.IconButton(Lang.IconPlanner);",
        "new": "            DrawBehaviorIcon(Lang.IconPlanner, valid ? \"航线方案：按照已设置的航点顺序派遣\" : \"航线方案无效：请设置 1 至 5 个航点\");",
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": """        else
        {
            ImGuiEx.IconButton(Lang.IconWarning);
        }
        void repop()""",
        "new": """        else
        {
            DrawBehaviorIcon(Lang.IconWarning, \"潜水艇行为设置无效，请打开设置检查\");
        }
        void DrawBehaviorIcon(string icon, string tooltip, string id = \"behavior\")
        {
            ImGuiEx.IconButton(icon, id);
            ImGuiEx.Tooltip(tooltip);
        }
        void repop()""",
    },
    {
        "file": r"AutoRetainer\UI\MainWindow\WorkshopUI.cs",
        "old": "Svc.Data.GetExcelSheet<SubmarineExploration>(ClientLanguage.Japanese).GetRowOrDefault(x)",
        "new": "Svc.Data.GetExcelSheet<SubmarineExploration>().GetRowOrDefault(x)",
    },
    {
        "file": r"AutoRetainer\UI\NeoUI\DeployablesTab.cs",
        "old": "Svc.Data.GetExcelSheet<SubmarineExploration>(ClientLanguage.Japanese).GetRowOrDefault(s)",
        "new": "Svc.Data.GetExcelSheet<SubmarineExploration>().GetRowOrDefault(s)",
    },
    {
        "file": r"AutoRetainer\Modules\Voyage\VoyageUtils.cs",
        "old": "Svc.Data.GetExcelSheet<SubmarineExploration>(ClientLanguage.Japanese).GetRow(x).Location.ToString()",
        "new": "Svc.Data.GetExcelSheet<SubmarineExploration>().GetRow(x).Location.ToString()",
    },
    {
        "file": r"AutoRetainer\Modules\Voyage\VoyageUtils.cs",
        "old": "justification = $\"Build is not {x.Configurations.Print()}\";",
        "new": "justification = $\"配件组合不是 {x.Configurations.Print()}\";",
    },
    {
        "file": r"AutoRetainer\Modules\Voyage\VoyageUtils.cs",
        "old": "justification = $\"Build is {conf}\";",
        "new": "justification = $\"配件组合为 {conf}\";",
    },
    {
        "file": r"AutoRetainer\Modules\Voyage\VoyageUtils.cs",
        "old": "ret.Add((x.Key, $\"submarine slot from {VoyageUtils.GetSubmarineExplorationName(x.Key)}\"));",
        "new": "ret.Add((x.Key, $\"解锁潜水艇栏位（来源：{VoyageUtils.GetSubmarineExplorationName(x.Key)}）\"));",
    },
    {
        "file": r"AutoRetainer\Modules\Voyage\VoyageUtils.cs",
        "old": "ret.Add((x.Item2.Point, $\"{GetSubmarineExplorationName(x.Item1)} on the path to {GetSubmarineExplorationName(unlock.Key)} not unlocked\"));",
        "new": "ret.Add((x.Item2.Point, $\"通往 {GetSubmarineExplorationName(unlock.Key)} 的路径中，{GetSubmarineExplorationName(x.Item1)} 尚未解锁\"));",
    },
    {
        "file": r"AutoRetainer\Modules\Voyage\VoyageUtils.cs",
        "old": "ret.Add((x.Value.Point, $\"{VoyageUtils.GetSubmarineExplorationName(x.Key)} not unlocked\"));",
        "new": "ret.Add((x.Value.Point, $\"{VoyageUtils.GetSubmarineExplorationName(x.Key)} 尚未解锁\"));",
    },
    {
        "file": r"AutoRetainer\Modules\Voyage\VoyageUtils.cs",
        "old": "if(plan == null) return \"No or unknown plan selected\";",
        "new": "if(plan == null) return \"未选择方案或方案不存在\";",
    },
    {
        "file": r"AutoRetainer\Modules\Voyage\VoyageUtils.cs",
        "old": "if(plan.Points.Count == 0) return $\"Plan {plan.GUID}\";",
        "new": "if(plan.Points.Count == 0) return $\"方案 {plan.GUID}\";",
    },
    {
        "file": r"AutoRetainer\Modules\Voyage\VoyageCalculator\SubmarineExplorationPretty.cs",
        "old": """        return $\"{Svc.Data.GetExcelSheet<SubmarineExploration>(ClientLanguage.Japanese).GetRowOrDefault(Row.RowId)?.Location}\";
    }

    public static string FancyDestination(this SubmarineExploration Row)
    {
        return $\"[{Svc.Data.GetExcelSheet<SubmarineExploration>(ClientLanguage.Japanese).GetRowOrDefault(Row.RowId)?.Location}] \" + Utils.UpperCaseStr(Row.Destination);""",
        "new": """        return $\"{Svc.Data.GetExcelSheet<SubmarineExploration>().GetRowOrDefault(Row.RowId)?.Location}\";
    }

    public static string FancyDestination(this SubmarineExploration Row)
    {
        var localizedRow = Svc.Data.GetExcelSheet<SubmarineExploration>().GetRowOrDefault(Row.RowId);
        return $\"[{localizedRow?.Location}] \" + Utils.UpperCaseStr(localizedRow?.Destination ?? Row.Destination);""",
    },
    {
        "file": r"ECommons\ECommons\ImGuiMethods\ImGuiEx\ImGuiEx.cs",
        "old": "Drag this selector to other selectors to set their values to the same",
        "new": "拖动此选项到其他同类选项，可快速复制当前设置",
    },
    # ============ 上游 c32b728 已引用但 AutoRetainerAPI 尚未同步的字段 ============
    {
        "file": r"AutoRetainerAPI\AutoRetainerAPI\Configuration\EntrustPlan.cs",
        "old": "    public bool ExcludeProtected = false;\n}",
        "new": "    public bool ExcludeProtected = false;\n    public List<uint> ExcludeItems = [];\n    public bool Forced = false;\n}",
    },
    {
        "file": r"AutoRetainerAPI\AutoRetainerAPI\Configuration\InventoryManagementSettings.cs",
        "old": "    public bool EnableCabinetAutoDelivery = false;\n    public bool EnableMirageAutoDelivery = false;",
        "new": "    public bool EnableCabinetAutoDelivery = false;\n    public bool EnableMirageAutoDelivery = false;\n    public bool CabinetOnlyNonGear = false;",
    },
]

LOCALIZATION_REFINEMENTS = [
    # ============ 界面残留英文与国服术语精修 ============
    (r"AutoRetainer\UI\NeoUI\!Definitions\NeoWindow.cs", 'base("AutoRetainer Configuration")', 'base("AutoRetainer 设置")'),
    (r"AutoRetainer\Services\AnomalyWindow.cs", 'base("AutoRetainer has detected anomalies")', 'base("AutoRetainer 异常记录")'),
    (r"AutoRetainer\Services\AnomalyWindow.cs", '["Date", "~Description", "Character"]', '["时间", "~说明", "角色"]'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\EntrustManager.cs", '$"Entrust plan {C.EntrustPlans.Count}"', '$"存放计划 {C.EntrustPlans.Count}"'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\EntrustManager.cs", '$"Entrust categories ({selectedPlan.EntrustCategories.Count} selected)###ecats"', '$"按类别存放（已选 {selectedPlan.EntrustCategories.Count} 项）###ecats"'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\EntrustManager.cs", '$"Entrust individual items ({selectedPlan.EntrustItems.Count} selected)###eitems"', '$"按物品存放（已选 {selectedPlan.EntrustItems.Count} 项）###eitems"'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\EntrustManager.cs", '$"Fast addition/removal"', '"快速添加与移除"'),
    (r"AutoRetainer\UI\NeoUI\AdvancedEntries\CharacterSync.cs", 'Notify.Error("未读取任何字元")', 'Notify.Error("未读取到任何角色")'),
    (r"AutoRetainer\UI\NeoUI\AdvancedEntries\ExpertTab.cs", 'DuoLog.Information($"Cleaned {i} entries")', 'DuoLog.Information($"已清理 {i} 条无效雇员记录")'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\RetainerTable.cs", '"\\nThis is manual processing plan"', '"\\n这是手动执行的存放计划"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\RetainerTable.cs", '"\\nClick to Entrust."', '"\\n点击立即存放物品。"'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\ExchangeLists.cs", '" (unavailable)"', '"（不可兑换）"'),
    (r"AutoRetainer\UI\Overlays\MultiModeOverlay.cs", 'ImGui.SetTooltip($"AutoRetainer was requested to temporarily wait for valid character on login screen. \\nLeft click - open AutoRetainer. \\nRight click - abort.")', 'ImGui.SetTooltip("AutoRetainer 正在登录界面等待可用角色。\\n左键点击 - 打开 AutoRetainer\\n右键点击 - 中止等待")'),
    (r"AutoRetainer\UI\Overlays\MultiModeOverlay.cs", '$"Single pass MultiMode enabled.\\nCharacters processed:\\n{MultiMode.SingleMultiMode?.Select(x => $"- {Censor.Character(x)}").Print("\\n")} \\n\\nLeft click - open AutoRetainer. \\nRight click - convert to regular Multi Mode."', '$"单轮多角色模式已启用。\\n待处理角色：\\n{MultiMode.SingleMultiMode?.Select(x => $"- {Censor.Character(x)}").Print("\\n")}\\n\\n左键点击 - 打开 AutoRetainer\\n右键点击 - 转为常规多角色模式"'),
    (r"AutoRetainer\UI\Overlays\MultiModeOverlay.cs", '$"Night mode enabled. \\nLeft click - open AutoRetainer. \\nRight click - disable."', '"夜间模式已启用。\\n左键点击 - 打开 AutoRetainer\\n右键点击 - 禁用夜间模式"'),
    (r"AutoRetainer\Helpers\Utils.cs", '$"Insufficient fuel. To ensure stable operation, you must have 30 or more ceruleum tanks, this is a hard requirement. You have only {fuelInInventory} ceruleum tanks. Please replenish your fuel. Character excluded from submarines."', '$"青磷水不足。为保证流程稳定，背包中至少需要 30 个青磷水；当前只有 {fuelInInventory} 个。请补充青磷水。该角色已停止处理潜水艇。"'),
    (r"AutoRetainer\Modules\BailoutManager.cs", '$"UI stuck during multi mode ({x}). Cleaning up operations and trying to resume.\\nAddon: ', '$"多角色模式的界面操作卡住（{x}）。正在清理当前操作并尝试恢复。\\n附加界面：'),
    (r"AutoRetainer\Modules\BailoutManager.cs", '"Stuck character select encountered. Retrying login..."', '"角色选择界面卡住，正在重新尝试登录……"'),
    (r"AutoRetainer\Modules\BailoutManager.cs", '"Disconnected. Trying to log back in..."', '"连接已断开，正在尝试重新登录……"'),
    (r"AutoRetainer\Modules\BailoutManager.cs", '"You need to restart your game to continue playing."', '"登录会话已失效，需要重启游戏才能继续。"'),
    (r"AutoRetainer\Modules\BailoutManager.cs", '"Wrath Combo autorotation is on. Autoretainer has turned it off."', '"Wrath Combo 的自动循环已开启，AutoRetainer 已将其关闭。"'),
    (r"AutoRetainer\Modules\BailoutManager.cs", '"Boss mod was active. Autoretainer has turned it off."', '"BossMod 处于启用状态，AutoRetainer 已将其关闭。"'),
    (r"AutoRetainer\Modules\BailoutManager.cs", '"Questionable was active. Autoretainer has turned it off."', '"Questionable 正在执行任务，AutoRetainer 已将其停止。"'),
    (r"AutoRetainer\Modules\BailoutManager.cs", '$"Movement stuck. Character excluded from submarines and retainers. Check your house registration."', '"角色移动卡住，已停止处理该角色的潜水艇和雇员。请检查房屋登记与传送设置。"'),
    (r"AutoRetainer\Modules\Voyage\VoyageMain.cs", '$"Your inventory is full. Character excluded from submarines."', '"背包空间不足，已停止处理该角色的潜水艇。"'),
    (r"AutoRetainer\Modules\Voyage\VoyageMain.cs", '$"Out of repair materials, could not repair {TaskRepairAll.Type} {TaskRepairAll.Name}"', '$"魔导修理材料不足，无法修理 {TaskRepairAll.Name}（{TaskRepairAll.Type}）。"'),
    (r"AutoRetainer\Modules\Multi\MultiMode.cs", '$"Your Auto Afk Switching Time option was incompatible with current AutoRetainer configuration and was set to (Never). This is not an error."', '"游戏的自动离开模式等待时间与当前 AutoRetainer 设置冲突，已改为“从不”。这不是错误。"'),
    (r"AutoRetainer\Modules\Multi\MultiMode.cs", '$"Your Idling Camera AFK option was incompatible with current AutoRetainer configuration and was set to (Disabled). This is not an error."', '"游戏的空闲镜头设置与当前 AutoRetainer 设置冲突，已将其关闭。这不是错误。"'),
    (r"AutoRetainer\Modules\GcHandin\GCContinuation.cs", '$"Purchasing {i}\'th item {itemInfo.Name} (venture)"', '$"正在兑换第 {i + 1} 项：{itemInfo.Name}（探险币）"'),
    (r"AutoRetainer\Modules\GcHandin\GCContinuation.cs", '$"Purchasing {i}\'th item {itemInfo.Name}"', '$"正在兑换第 {i + 1} 项：{itemInfo.Name}"'),
    (r"AutoRetainer\UI\NeoUI\Experiments\Notifications.cs", '"当有雇员完成探险时显示复盖层通知"', '"有雇员完成探险时显示覆盖层通知"'),
    (r"AutoRetainer\UI\NeoUI\Experiments\Notifications.cs", '"在副本或战斗中不显示复盖层"', '"在副本或战斗中隐藏覆盖层"'),
    (r"AutoRetainer\UI\NeoUI\Experiments\Notifications.cs", '"忽略未在多重模式中启用的其他角色"', '"忽略未启用多角色模式的其他角色"'),
    (r"AutoRetainer\UI\NeoUI\MiscTab.cs", '.Section("效能")', '.Section("性能")'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\GeneralSettings.cs", '"当当探险币耗尽时触发"', '"探险币不足时触发"'),
    (r"AutoRetainer\UI\Windows\SingletonNotifyWindow.cs", '"为防止资料遗失，插件载入已中止。"', '"为防止数据丢失，已中止加载插件。"'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\GCCharacterConfiguration.cs", '["~Character", "计划", "筹备模式"]', '["~角色", "计划", "筹备模式"]'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\InventoryCleanupEntries\CleanupCharacterConfiguration.cs", '["~Character", "计划"]', '["~角色", "计划"]'),
    (r"AutoRetainer\UI\Overlays\AutoGCHandinOverlay.cs", 'base("AutoRetainer GC Handin overlay",', 'base("AutoRetainer 筹备稀有品覆盖层",'),
    (r"AutoRetainer\UI\Overlays\MarketCooldownOverlay.cs", 'base("AutoRetainer MarketCooldownOverlay",', 'base("AutoRetainer 市场冷却覆盖层",'),
    (r"AutoRetainer\Services\AnomalyWindow.cs", 'BeginDefaultTable("Anomanies",', 'BeginDefaultTable("异常记录",'),
    (r"AutoRetainer\Scheduler\Tasks\TaskRecursivelyBuyFuel.cs", 'PluginLog.Warning("Unable to find ceruleum tanks in the Free Company credit shop.")', 'PluginLog.Warning("未在部队用品商店中找到青磷水。")'),
    (r"AutoRetainer\UI\MainWindow\AutoRetainerWindow.cs", '"为避免不必要的后果，使用AutoRetainer时请遵守下列规则 :"', '"为避免不必要的后果，使用 AutoRetainer 时请遵守以下规则："'),
    (r"AutoRetainer\UI\MainWindow\AutoRetainerWindow.cs", '"1. 不要在游戏聊天中提及您使用AutoRetainer;"', '"1. 不要在游戏聊天中提及你正在使用 AutoRetainer；"'),
    (r"AutoRetainer\UI\MainWindow\AutoRetainerWindow.cs", '"3. 确保您的实际游戏+AutoRetainer使用时间每天不超过16小时；确保在雇员/潜水艇检查流程之间存在非活动间隔;"', '"3. 每天实际运行游戏和 AutoRetainer 的时间不要超过 16 小时，并在雇员或潜水艇处理流程之间留出空闲时间；"'),
    (r"AutoRetainer\UI\MainWindow\AutoRetainerWindow.cs", '"4. 永远不要回应那些试图透过交易或聊天进行所谓\'机器人检测\'的玩家；应立即将这些玩家加入黑名单;"', '"4. 不要回应通过交易或聊天进行所谓“机器人检测”的玩家；请立即将其加入黑名单；"'),
    (r"AutoRetainer\UI\MainWindow\AutoRetainerWindow.cs", '"违反这些规则可能导致您的帐号受到处罚。"', '"违反这些规则可能导致你的账号受到处罚。"'),
    (r"AutoRetainer\UI\MainWindow\AutoRetainerWindow.cs", '"您不得将 AutoRetainer 用于RMT行为或其他商业用途。如果您将其用于上述用途，我们将不提供任何支援。"', '"不得将 AutoRetainer 用于 RMT 或其他商业用途。用于上述用途时，我们不会提供任何支持。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"本分页将检查您的配置是否有常见问题，您可以在联络技术支援前自行解决这些问题。"', '"此页面会检查配置中的常见问题，方便你在联系技术支持前自行排查。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"已启用DontLogout调试选项"', '"已启用 DontLogout 调试选项。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"已启用传送功能但未安装或未加载 Lifestream 插件。在此配置下 AutoRetainer 无法运作。请禁用传送功能或安装 Lifestream 插件。"', '"已启用传送功能，但未安装或加载 Lifestream 插件。AutoRetainer 无法在此配置下运行，请禁用传送功能或安装 Lifestream。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"您正在访问其他服务器。必须返回原始服务器后，AutoRetainer才能继续处理此角色。"', '"当前正在跨服。返回所属服务器后，AutoRetainer 才能继续处理此角色。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"目前角色已完全排除在AutoRetainer处理之外。请前往设置→排除项进行变更。"', '"当前角色已被 AutoRetainer 完全排除。请前往“设置 → 排除项”修改。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"目前角色已被排除在雇员清单外。请前往设置→排除项进行变更。"', '"当前角色已被排除在雇员列表外。请前往“设置 → 排除项”修改。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"当前角色已被排除在远征探险清单外。请前往设置→排除项进行变更。"', '"当前角色已被排除在远征探索列表外。请前往“设置 → 排除项”修改。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"已启用简单传送选项。此选项不如在Lifestream中登记房屋可靠。如遇到传送问题，请考虑禁用此选项并在Lifestream中登记您的房屋。"', '"已启用简易传送。此方式不如在 Lifestream 中登记房屋可靠；如遇传送问题，请关闭此选项并登记房屋。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"部分角色已启用了\\"等待所有待处理潜艇\\"选项。这代表对于这些角色，AutoRetainer 会等到所有潜艇回归后才开始处理。将游标悬停在此处可查看启用了此选项的角色清单。"', '"部分角色启用了“等待所有待处理潜艇”。AutoRetainer 会等这些角色的全部潜艇返航后再开始处理。鼠标悬停可查看角色列表。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"潜艇已启用「即使已登录也等待」选项。这代表即使你已在线上，AutoRetainer 仍会等到该角色的所有潜艇任务完成后才进行处理。"', '"潜艇已启用“即使已登录也等待”。即使角色当前在线，AutoRetainer 也会等该角色的全部潜艇返航后再处理。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"雇员已启用\\"即使已登录也等待\\"选项。这代表即使你已在线上，AutoRetainer 仍会等到该角色的所有雇员探险完成后才进行处理。"', '"雇员已启用“即使已登录也等待”。即使角色当前在线，AutoRetainer 也会等该角色的全部雇员探险完成后再处理。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"你的一些雇员设置了手动存放计划。这些计划在重新派遣雇员后不会自动执行，只能透过点击覆盖界面上的按钮来手动触发。将游标悬停以查看名单。"', '"部分雇员使用手动存放计划。重新派遣后不会自动执行，只能点击覆盖层按钮触发。鼠标悬停可查看列表。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"你的一些雇员存放计划先前已被删除。这些雇员将不会存放任何物品。将游标悬停以查看名单。"', '"部分雇员使用的存放计划已被删除，因此不会存放任何物品。鼠标悬停可查看列表。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"侦测到 Simple Tweaks 插件。任何与雇员或潜水艇相关的微调都可能对 AutoRetainer 的功能造成负面影响。请确保微调设置不会干扰 AutoRetainer 的运作。"', '"检测到 Simple Tweaks 插件。与雇员或潜水艇有关的调整可能干扰 AutoRetainer，请检查相关设置。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"侦测到 Pandora\'s Box 插件。在 AutoRetainer 启用时自动执行动作可能会造成负面影响。请确保当 AutoRetainer 处于活动状态时，Pandora\'s Box 不会自动执行任何动作。"', '"检测到 Pandora\'s Box 插件。请确保 AutoRetainer 运行时，Pandora\'s Box 不会自动执行动作。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"侦测到 Automaton 插件。在 AutoRetainer 启用时自动执行动作或自动输入数值可能会造成负面影响。请确保在 AutoRetainer 活动期间，Automaton 不会自动执行动作。"', '"检测到 Automaton 插件。请确保 AutoRetainer 运行时，Automaton 不会自动执行动作或输入数值。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"侦测到 RotationSolver 插件。在 AutoRetainer 启用时自动执行技能可能会造成负面影响。请确保在 AutoRetainer 活动期间，RotationSolver 不会自动执行动作。"', '"检测到 RotationSolver 插件。请确保 AutoRetainer 运行时，RotationSolver 不会自动执行技能或其他动作。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"侦测到 BossMod 插件。在 AutoRetainer 启用时自动执行动作可能会造成负面影响。请确保在 AutoRetainer 活动期间，BossMod 不会自动执行动作。"', '"检测到 BossMod 插件。请确保 AutoRetainer 运行时，BossMod 不会自动执行动作。"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"如果 5 分钟内有雇员将完成探险，则停留在雇员选单中"', '"如果 5 分钟内有雇员将完成探险，则停留在雇员菜单中"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"AutoRetainer尝试解除卡死前的超时时间(秒)"', '"AutoRetainer 尝试解除卡死前的超时时间（秒）"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"在插件UI栏显示多角色模式复选框"', '"在插件界面栏显示多角色模式复选框"'),
    (r"AutoRetainer\UI\MainWindow\TroubleshootingUI.cs", '"雇员选单延迟(秒)"', '"雇员菜单延迟（秒）"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\CharaConfig.cs", '此设置类似于全域选项，但应用於单一角色。启用后，AutoRetainer 将在登录角色之前等待所有远征探险返回。如果您因其他原因已经登录，它仍然会重新派遣已完成的潜水艇/飞艇，除非全域设置「即使已登录也等待」也同时开启。', '此设置与全局选项类似，但仅应用于单个角色。启用后，AutoRetainer 会在登录前等待该角色的全部远征探索返回。如果角色因其他原因已登录，插件仍会重新派遣已完成的潜水艇或飞艇，除非同时启用了全局设置“即使已登录也等待”。'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\CharaConfig.cs", '"标记此图示的选项将使用全域配置中的值"', '"带此图标的选项使用全局配置值"'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeCommon.cs", '"你必须在 Lifestream 插件中为每个角色注册房屋，此选项才会生效，或者启用简易传送"', '"请在 Lifestream 中为每个角色登记房屋，或启用简易传送，否则此功能不会生效。"'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeCommon.cs", '警告：此选项比在Lifestream中注册房屋更不可靠。请仅在必要时使用。', '警告：此方式不如在 Lifestream 中登记房屋可靠，请仅在必要时使用。'),
    (r"AutoRetainer\UI\NeoUI\AdvancedEntries\CharacterSync.cs", '"一键删除已不存在的角色资料"', '"一键删除已不存在的角色数据"'),
    (r"AutoRetainer\UI\NeoUI\AdvancedEntries\CharacterSync.cs", '"3. 确保你登录了正确的帐号，并按下 CTRL+A 全选后 CTRL+C 复制整个页面内容。"', '"3. 确认已登录正确的账号，按 CTRL+A 全选，再按 CTRL+C 复制整个页面内容。"'),
    (r"AutoRetainer\UI\NeoUI\AdvancedEntries\CharacterSync.cs", '"准备角色资料清理"', '"准备清理角色数据"'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\CharaOrder.cs", '"删除资料"', '"删除数据"'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\CharaOrder.cs", '"重置此角色的部队资料与潜艇资料。资料将在你登录并访问管制面板后重新生成。"', '"重置此角色的部队和潜艇数据。登录并访问管制面板后会重新生成。"'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\CharaOrder.cs", '$"按住CTRL + 左键以删除储存的角色资料。重新登录后会自动重建。"', '$"按住 CTRL 并左键点击可删除保存的角色数据。重新登录后会自动重建。"'),
    (r"AutoRetainer\UI\UIUtils.cs", '$"已在 Lifestream 中登记部队房屋并设置路径。将传送你到部队房屋以重新派遣远征探险。如已启用，也会传送你到部队房屋以重新派遣雇员。\\n地址: {Svc.Data.GetExcelSheet<Aetheryte>().GetRowOrDefault((uint)data.FC.ResidentialDistrict)?.Territory.Value.PlaceNameRegion.Value.Name}，区 {data.FC.Ward + 1}，地块 {data.FC.Plot + 1}"', '$"已在 Lifestream 中登记部队房屋并设置路径。插件会传送至部队房屋重新派遣远征探索；如已启用，也会重新派遣雇员。\\n地址：{Svc.Data.GetExcelSheet<Aetheryte>().GetRowOrDefault((uint)data.FC.ResidentialDistrict)?.Territory.Value.PlaceNameRegion.Value.Name}，第 {data.FC.Ward + 1} 区，{data.FC.Plot + 1} 号地"'),
    (r"AutoRetainer\UI\UIUtils.cs", '$"已在 Lifestream 中登记私人房屋并设置路径。将传送你到私人房屋以重新派遣雇员。\\n地址: {Svc.Data.GetExcelSheet<Aetheryte>().GetRowOrDefault((uint)data.Private.ResidentialDistrict)?.Territory.Value.PlaceNameRegion.Value.Name}，区 {data.Private.Ward + 1}，地块 {data.Private.Plot + 1}"', '$"已在 Lifestream 中登记私人房屋并设置路径。插件会传送至私人房屋重新派遣雇员。\\n地址：{Svc.Data.GetExcelSheet<Aetheryte>().GetRowOrDefault((uint)data.Private.ResidentialDistrict)?.Territory.Value.PlaceNameRegion.Value.Name}，第 {data.Private.Ward + 1} 区，{data.Private.Plot + 1} 号地"'),
    (r"AutoRetainer\UI\UIUtils.cs", '"自动侦测新按键"', '"自动检测新按键"'),
    (r"AutoRetainer\UI\Windows\SingletonNotifyWindow.cs", '"关闭此窗口且不载入 AutoRetainer"', '"关闭窗口且不加载 AutoRetainer"'),
    (r"AutoRetainer\UI\Windows\SingletonNotifyWindow.cs", '"载入 AutoRetainer"', '"加载 AutoRetainer"'),
    (r"AutoRetainer\UI\Statistics\VentureStatsManager.cs", '"重新载入"', '"重新加载"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", '$"GetCurrentTargetCharacter: {MultiMode.GetCurrentTargetCharacter()}"', '$"当前目标角色：{MultiMode.GetCurrentTargetCharacter()}"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", '$"IsCurrentCharacterDone: {MultiMode.IsCurrentCharacterDone()}"', '$"当前角色已处理完毕：{MultiMode.IsCurrentCharacterDone()}"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", '$"NextInteraction: {Math.Max(0, MultiMode.NextInteractionAt - Environment.TickCount64)}"', '$"距下次操作：{Math.Max(0, MultiMode.NextInteractionAt - Environment.TickCount64)} 毫秒"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", '$"EnsureCharacterValidity: {MultiMode.EnsureCharacterValidity(true)}"', '$"角色有效：{MultiMode.EnsureCharacterValidity(true)}"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", '$"IsInteractionAllowed: {MultiMode.IsInteractionAllowed()}"', '$"允许交互：{MultiMode.IsInteractionAllowed()}"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", '$"GetPreferredCharacter: {MultiMode.GetPreferredCharacter()}"', '$"首选角色：{MultiMode.GetPreferredCharacter()}"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", '$"IsAllRetainersHaveMoreThan15Mins: {MultiMode.IsAllRetainersHaveMoreThan15Mins()}"', '$"所有雇员剩余时间均超过 15 分钟：{MultiMode.IsAllRetainersHaveMoreThan15Mins()}"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", '$"Target ?? Preferred: {MultiMode.GetCurrentTargetCharacter() ?? MultiMode.GetPreferredCharacter()}"', '$"目标或首选角色：{MultiMode.GetCurrentTargetCharacter() ?? MultiMode.GetPreferredCharacter()}"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", '$"LastLongin: {MultiMode.LastLogin:X16}"', '$"上次登录角色：{MultiMode.LastLogin:X16}"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", '$"AnyRetainersAvailable: {MultiMode.AnyRetainersAvailable()}"', '$"存在可处理雇员：{MultiMode.AnyRetainersAvailable()}"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", '$"IsAnySelectedRetainerFinishesWithin, 60: {MultiMode.IsAnySelectedRetainerFinishesWithin(60)}"', '$"有雇员将在 60 秒内完成：{MultiMode.IsAnySelectedRetainerFinishesWithin(60)}"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", '$"IsAnySelectedRetainerFinishesWithin, 5*60: {MultiMode.IsAnySelectedRetainerFinishesWithin(5 * 60)}"', '$"有雇员将在 5 分钟内完成：{MultiMode.IsAnySelectedRetainerFinishesWithin(5 * 60)}"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", '$"Chatacter {data}\\n  GetNeededVentureAmount: {data.GetNeededVentureAmount()}"', '$"角色 {data}\\n  所需探险币：{data.GetNeededVentureAmount()}"'),
    (r"AutoRetainer\UI\NeoUI\AdvancedEntries\ExpertTab.cs", '"插件运作期间任务完成的行为："', '"插件运行期间任务完成的行为："'),
    (r"AutoRetainer\UI\NeoUI\AdvancedEntries\ExpertTab.cs", '"在部队工房中显示远航探险"', '"在部队工房中显示远航探索"'),
    (r"AutoRetainer\UI\NeoUI\AdvancedEntries\ExpertTab.cs", '"AutoRetainer尝试解除卡死前的超时时间(秒)"', '"AutoRetainer 尝试解除卡死前的超时时间（秒）"'),
    (r"AutoRetainer\UI\NeoUI\AdvancedEntries\ExpertTab.cs", '"在插件UI栏显示多角色模式复选框"', '"在插件界面栏显示多角色模式复选框"'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeDeployables.cs", 'public override string Path => "多角色模式/远征探险";', 'public override string Path => "多角色模式/远航探索";'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeDeployables.cs", '启用后，AutoRetainer 将等待所有远征探险返回后才登录该角色。如果你因其他原因已登录，它仍会重新派遣已完成的潜水艇，除非全局设置“即使已登录也等待”也已开启。', '启用后，AutoRetainer 会等待所有远航探索返回后再登录该角色。如果角色因其他原因已登录，插件仍会重新派遣已完成的潜水艇，除非同时启用了全局设置“即使已登录也等待”。'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeDeployables.cs", '如果等待其他远征探险返回的时间将超过此分钟数，AutoRetainer 将忽略“等待航程完成”和“即使已登录也等待”设置。', '如果等待其他远航探索返回所需的时间超过此值，AutoRetainer 将忽略“等待航程完成”和“即使已登录也等待”。'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeDeployables.cs", '"处理完所有远征探险后关闭游戏"', '"处理完所有远航探索后关闭游戏"'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeDeployables.cs", '"如果有远征探险将在此小时内返回，则不关闭游戏"', '"若有远航探索将在此小时数内返回，则不关闭游戏"'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeDeployables.cs", '$"若要启用/禁用其他角色的燃料购买，请前往「功能、排除与排序」区块。"', '$"如需更改其他角色的燃料购买设置，请前往“功能、排除与排序”。"'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeDeployables.cs", '"部属完成后退出游戏"', '"部署完成后退出游戏"'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\MultiModeDeployables.cs", '"重要提示：启用后，多角色模式将仅处理远征探险，不处理雇员。"', '"重要：启用后，多角色模式只处理远航探索，不处理雇员。"'),
    (r"AutoRetainer\UI\NeoUI\DeployablesTab.cs", 'public override string Path => "远征探险";', 'public override string Path => "远航探索";'),
    (r"AutoRetainer\UI\NeoUI\DeployablesTab.cs", '$"配置项目:"', '$"配件组合："'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\InventoryCleanupEntries\CleanupCharacterConfiguration.cs", '$"在这边可以将预设的背包清理清单指派给已注册角色。"', '$"可在此为已记录的角色分配预设背包清理方案。"'),
    (r"AutoRetainer\UI\NeoUI\Experiments\NightMode.cs", '$"- 游戏看起来可能会像当机，但在你重新激活游戏窗口后，请给它最多 5 秒的时间恢复运作。\\n"', '$"- 游戏画面可能会暂时卡死；重新激活游戏窗口后，请等待最多 5 秒恢复。\\n"'),
    (r"AutoRetainer\UI\MainWindow\MultiModeTab\MultiModeUI.cs", 'ImGui.CollapsingHeader("Debug")', 'ImGui.CollapsingHeader("调试")'),
    (r"AutoRetainer\UI\Windows\VenturePlanner.cs", 'ImGui.CollapsingHeader("Debug")', 'ImGui.CollapsingHeader("调试")'),
    (r"AutoRetainer\UI\Windows\VenturePlanner.cs", 'ImGuiEx.InputUint("Index", ref adata.VenturePlanIndex)', 'ImGuiEx.InputUint("索引", ref adata.VenturePlanIndex)'),
    (r"AutoRetainer\UI\Windows\SingletonNotifyWindow.cs", 'base("AutoRetainer - 警告!")', 'base("AutoRetainer - 警告！")'),
    (r"AutoRetainer\Modules\GcHandin\AutoGCHandinUI.cs", '"筹备稀有品完成时发送托盘通知（需要NotificationMaster插件）"', '"筹备稀有品完成时发送托盘通知（需要 NotificationMaster 插件）"'),
    (r"AutoRetainer\UI\NeoUI\MiscTab.cs", '"筹备稀有品完成时发送托盘通知（需要NotificationMaster插件）"', '"筹备稀有品完成时发送托盘通知（需要 NotificationMaster 插件）"'),
    (r"AutoRetainer\UI\NeoUI\MultiModeEntries\CharaOrder.cs", '$"按住CTRL + 左键以永久删除角色数据，该角色将完全排除在AutoRetainer的处理范围之外。"', '$"按住 CTRL 并左键点击可永久删除角色数据，并将该角色完全排除在 AutoRetainer 的处理范围外。"'),
    (r"AutoRetainer\UI\NeoUI\UserInterface.cs", '"这将使AutoRetainer在第二个游戏客户端中自动跳过加载，除非在主要客户端中禁用此选项"', '"AutoRetainer 会自动跳过第二个游戏客户端，除非在主客户端中关闭此选项。"'),
    (r"AutoRetainer\UI\NeoUI\RetainersTab.cs", '"未选择任何项目"', '"未选择"'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\InventoryManagementCommon.cs", '"未选择任何项目"', '"未选择"'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\InventoryManagementCommon.cs", '"如果你有使用 Discard Helper 插件，可以点击此按钮导入项目。这些项目将与你现有的清单合并。请按住 CTRL 并点击。"', '"可从 Discard Helper 导入物品并与现有清单合并。请按住 CTRL 并点击。"'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\ExchangeLists.cs", '"将此计划设为预设计划，当前预设计划将会被覆盖。按住CTRL + 左键"', '"设为预设计划并覆盖当前预设。按住 CTRL 并左键点击。"'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\ExchangeLists.cs", '"删除此计划。按住CTRL + 左键"', '"删除此计划。按住 CTRL 并左键点击。"'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\GCDeliveryEntries\ExchangeLists.cs", '"清除清单(按住 CTRL + 左键)"', '"清除清单（按住 CTRL 并左键点击）"'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\InventoryCleanupEntries\InventoryCleanupCommon.cs", '"将此计划设为预设计划，当前预设计划将会被覆盖。按住CTRL + 左键"', '"设为预设计划并覆盖当前预设。按住 CTRL 并左键点击。"'),
    (r"AutoRetainer\UI\NeoUI\InventoryManagementEntries\InventoryCleanupEntries\InventoryCleanupCommon.cs", '"删除此计划。按住CTRL + 左键"', '"删除此计划。按住 CTRL 并左键点击。"'),
]

# 在精确补丁之后统一常见台服措辞和历史译名。这里只替换中文词组，
# 不触碰游戏 Addon 名称、命令、IPC 键或其他程序标识。
GLOBAL_LOCALIZATION_REFINEMENTS = [
    ("远征探险", "远航探索"),
    ("远征探索", "远航探索"),
    ("远航探险", "远航探索"),
    ("遠征探險", "远航探索"),
    ("遠征探索", "远航探索"),
    ("遠航探索", "远航探索"),
    ("全域", "全局"),
    ("资料", "数据"),
    ("資料", "数据"),
    ("储存", "保存"),
    ("儲存", "保存"),
    ("栏位", "槽位"),
    ("欄位", "槽位"),
    ("选单", "菜单"),
    ("選單", "菜单"),
    ("图示", "图标"),
    ("圖示", "图标"),
    ("侦测", "检测"),
    ("偵測", "检测"),
    ("载入", "加载"),
    ("載入", "加载"),
    ("运作", "运行"),
    ("運作", "运行"),
    ("支援", "支持"),
    ("游标", "鼠标"),
    ("遊標", "鼠标"),
    ("透过", "通过"),
    ("透過", "通过"),
    ("帐号", "账号"),
    ("帳號", "账号"),
    ("分页", "页面"),
    ("分頁", "页面"),
    ("联络", "联系"),
    ("聯絡", "联系"),
    ("贴上", "粘贴"),
    ("貼上", "粘贴"),
    ("区块", "区域"),
    ("區塊", "区域"),
    ("部属完成", "部署完成"),
    ("当机", "卡死"),
    ('$"loading bailoutTitleRestart.png"', '"正在加载界面…"'),
    ('$"loading timer.png"', '"正在加载界面…"'),
    ('$"loading multi.png"', '"正在加载界面…"'),
    ('$"loading bellalert.png"', '"正在加载界面…"'),
    ('$"loading Night.png"', '"正在加载界面…"'),
    ('$"loading submarine.png"', '"正在加载界面…"'),
    ('$"loading bell.png"', '"正在加载界面…"'),
    ('$"loading notify.png"', '"正在加载界面…"'),
    ('$"loading wait.png"', '"正在加载界面…"'),
]


def refine_localization(text):
    for old, new in GLOBAL_LOCALIZATION_REFINEMENTS:
        text = text.replace(old, new)
    return text


def main():
    all_patches = PATCHES + [
        {"file": file, "old": old, "new": new}
        for file, old, new in LOCALIZATION_REFINEMENTS
    ]
    ok = 0
    failed = []
    for p in all_patches:
        fp = os.path.join(ROOT, p["file"])
        if not os.path.exists(fp):
            failed.append((p, "文件不存在"))
            continue
        with io.open(fp, encoding="utf-8", errors="replace") as f:
            text = f.read()
        final_new = refine_localization(p["new"])
        if p.get("idempotent_marker") and p["idempotent_marker"] in text:
            ok += 1
            continue
        if p["old"] not in text:
            # 幂等：目标文本已存在（补丁曾直接提交进源码，或已应用过）
            if final_new and final_new in text:
                ok += 1
                continue
            failed.append((p, "匹配失败（上游可能改动过此处）"))
            continue
        if final_new in text and text.count(p["old"]) == text.count(final_new):
            ok += 1
            continue
        text = text.replace(p["old"], final_new)
        with io.open(fp, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        ok += 1

    for root, dirs, files in os.walk(os.path.join(ROOT, "AutoRetainer")):
        dirs[:] = [d for d in dirs if d not in ("bin", "obj")]
        for filename in files:
            if not filename.endswith(".cs"):
                continue
            fp = os.path.join(root, filename)
            with io.open(fp, encoding="utf-8", errors="replace") as f:
                text = f.read()
            refined = refine_localization(text)
            if refined != text:
                with io.open(fp, "w", encoding="utf-8", newline="") as f:
                    f.write(refined)

    print(f"补丁应用成功: {ok}/{len(all_patches)}")
    if failed:
        retry_failed = []
        for p, _ in failed:
            fp = os.path.join(ROOT, p["file"])
            if not os.path.exists(fp):
                retry_failed.append((p, "文件不存在"))
                continue
            with io.open(fp, encoding="utf-8", errors="replace") as f:
                text = f.read()
            final_new = refine_localization(p["new"])
            if p.get("idempotent_marker") and p["idempotent_marker"] in text:
                continue
            if final_new and final_new in text:
                continue
            if p["old"] in text:
                text = text.replace(p["old"], final_new)
                with io.open(fp, "w", encoding="utf-8", newline="") as f:
                    f.write(text)
                continue
            retry_failed.append((p, "重试后仍匹配失败（上游可能改动过此处）"))
        failed = retry_failed

    if failed:
        print("以下补丁失败，需要人工处理:")
        for p, reason in failed:
            print(f"  - {p['file']}: {reason}")
        sys.exit(1)


if __name__ == "__main__":
    main()
