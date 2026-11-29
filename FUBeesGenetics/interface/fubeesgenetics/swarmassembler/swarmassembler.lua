local statusLabels = {
  READY = "Ready to encapsulate", QUEEN = "Insert an adult Queen with a valid genome.",
  DRONES = "At least 1,000 matching Drones are required.",
  POD = "Insert an empty Capture Pod.", CHIP = "Insert an A.I. Chip.",
  OUTPUT = "Clear the output slot.", WORKING = "Encapsulating swarm...",
  RECOVERY = "Clear the input slots to recover the reserved items."
}
local arrow = "/interface/fubeesgenetics/swarmassembler/arrowfull.png?setcolor=ffaf4d"
local cache, pending, current, containerId, elapsed, queued

local function setText(name, value)
  if cache[name] == value then return end
  widget.setText(name, value)
  cache[name] = value
end

-- FU bee sheets face right. Cover the native icon and draw the same
-- sheet flipped, only for the queen and drone slots.
local function beeKey(item)
  if not item then return "" end
  local params = item.parameters
  local species = ""
  if type(params) == "table" then
    local lineage = params.hybridLineage
    if type(lineage) == "table" and type(lineage.speciesId) == "string" then
      species = lineage.speciesId
    end
    if type(params.genome) == "string" then species = species .. params.genome end
  end
  return item.name .. species
end

local function flippedBeeIcon(item)
  local data = root.itemConfig(item)
  local icon = data and data.config and data.config.inventoryIcon
  local image
  if type(icon) == "string" then
    image = icon
  elseif type(icon) == "table" then
    local first = icon[1]
    if type(first) == "string" then image = first
    elseif type(first) == "table" then image = first.image end
  end
  if type(image) ~= "string" or image == "" then return nil end
  if image:sub(1, 1) ~= "/" then
    local directory = data.directory or ""
    if directory ~= "" and directory:sub(-1) ~= "/" then directory = directory .. "/" end
    image = directory .. image
  end
  return image .. "?flipx"
end

local function refreshBeeIcons()
  for slot = 0, 3 do
    local item = world.containerItemAt(containerId, slot)
    local key = beeKey(item)
    if cache["bee" .. slot] ~= key then
      cache["bee" .. slot] = key
      local name, cover = "slotBee" .. slot, "slotCover" .. slot
      local icon = item and flippedBeeIcon(item)
      if icon then
        widget.setImage(name, icon)
        widget.setVisible(name, true)
        widget.setVisible(cover, true)
      else
        widget.setVisible(name, false)
        widget.setVisible(cover, false)
      end
    end
  end
end

local function render(state)
  current = state
  local p = state.preview
  local ready = state.status == "READY"
  if cache.ready ~= ready then widget.setButtonEnabled("encapsulate", ready); cache.ready = ready end
  setText("status", statusLabels[state.status] or "Machine unavailable.")
  setText("drones", p and string.format("Drones: %d | Batch: %d", state.count, p.tier * 1000)
    or string.format("Drones: %d / 1000", state.count))
  setText("size", p and string.format("Size: %d%% | Bonus: +%d%%", math.floor(p.scale * 100 + 0.5),
    (p.tier - 1) * 10) or "Size: —")
  setText("damage", p and string.format("Damage: %g", p.damage) or "Damage: —")
  setText("health", p and string.format("Health: %g HP", p.health) or "Health: —")
  setText("armor", p and string.format("Armor: %g", p.armor) or "Armor: —")
  setText("speed", p and string.format("Speed: %g blocks/s", p.speed) or "Speed: —")
  setText("regen", p and string.format("Regen: %g HP/s", p.regen) or "Regen: —")
  setText("element", p and p.elementName or "—")
  setText("petName", p and p.name or "")
  if cache.element ~= (p and p.element or "") then
    cache.element = p and p.element or ""
    if p then widget.setImage("elementIcon", "/interface/elements/" .. p.element .. ".png") end
    widget.setVisible("elementIcon", p ~= nil)
  end
  local pixels = math.floor(state.progress * 40)
  if cache.pixels ~= pixels then
    if pixels > 0 then widget.setImage("arrowFill", arrow .. string.format("?crop=0;0;%d;22", pixels)) end
    widget.setVisible("arrowFill", pixels > 0)
    cache.pixels = pixels
  end
  setText("time", state.seconds > 0 and (state.seconds .. " s") or "")
end

function init()
  cache, elapsed = {}, 1
  containerId = pane.containerEntityId()
  widget.setButtonEnabled("encapsulate", false)
  widget.setVisible("arrowFill", false)
  widget.setVisible("elementIcon", false)
  for slot = 0, 3 do
    widget.setVisible("slotBee" .. slot, false)
    widget.setVisible("slotCover" .. slot, false)
  end
  refreshBeeIcons()
end

function encapsulate()
  if not current or current.status ~= "READY" or not cache.ready then return end
  widget.setButtonEnabled("encapsulate", false)
  cache.ready = false
  queued = current.preview
end

function update(dt)
  if not world.entityExists(containerId) then pane.dismiss(); return end
  elapsed = elapsed + dt
  if pending and pending:finished() then
    if pending:succeeded() and pending:result() then render(pending:result()) end
    pending = nil
  end
  if not pending and queued then
    pending = world.sendEntityMessage(containerId, "fubeesgenetics.swarm.encapsulate", queued)
    queued = nil
  elseif not pending and elapsed >= 1 then
    elapsed = 0
    refreshBeeIcons()
    pending = world.sendEntityMessage(containerId, "fubeesgenetics.swarm.getState")
  end
end
