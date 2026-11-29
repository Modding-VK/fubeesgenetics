require "/scripts/fubeesgenetics/filtercontract.lua"
local traits = fubeesFilter.traits
local modeToId, idToMode = fubeesFilter.modeToId, fubeesFilter.idToMode
local statuses = {
  WAITING_INPUT = "Waiting for input", WAITING_OUTPUTS = "Waiting for outputs to be cleared",
  RECOVERY_HOLD = "Recovery pending — preserving item",
  PROCESSING = "Processing..."
}
local results = {
  NONE = "—", PROFILE_INITIALIZED = "Genetic profile initialized", APPROVED = "Approved",
  REJECTED_INVALID_ITEM = "Rejected — invalid item",
  REJECTED_NOT_INSPECTED = "Rejected — genome not inspected",
  REJECTED_INVALID_GENOME = "Rejected — invalid genome",
  REJECTED_INCOMPATIBLE_SUBSPECIES = "Rejected — incompatible subspecies",
  REJECTED_GENETIC_CRITERIA = "Rejected — genetic criteria"
}

local function updateHelp(dt)
  local canvas = self.helpCanvas
  if self.editing then return end
  local pos = canvas:mousePosition()
  local mx, my = pos and pos[1], pos and pos[2]
  local key = self.helpKey
  if not self.helpMouseKnown or mx ~= self.helpMouseX or my ~= self.helpMouseY then
    self.helpMouseKnown, self.helpMouseX, self.helpMouseY = true, mx, my
    key = nil
    if pos then
      for _, region in ipairs(self.helpRegions) do
        local r = region.rect
        if mx >= r[1] and mx < r[3] and my >= r[2] and my < r[4] then
          key = region.key; break
        end
      end
    end
  end
  if key ~= self.helpKey then self.helpKey, self.helpElapsed = key, 0
  else self.helpElapsed = self.helpElapsed + dt end
  if not key or self.helpElapsed < 0.35 then
    if self.helpVisible then canvas:clear(); self.helpVisible = false end
    return
  end
  local w, h = 260, 44
  local x = math.max(6, math.min(self.helpSize[1] - w - 6, pos[1] + 12))
  local y = math.max(6, math.min(self.helpSize[2] - h - 6, pos[2] - h - 12))
  if self.helpVisible and self.helpDrawKey == key and self.helpDrawX == x and self.helpDrawY == y then return end
  canvas:clear()
  self.helpVisible, self.helpDrawKey, self.helpDrawX, self.helpDrawY = true, key, x, y
  canvas:drawRect({x,y,x+w,y+h}, "#526978")
  canvas:drawRect({x+1,y+1,x+w-1,y+h-1}, "#1b2b35")
  canvas:drawText(self.helpTexts[key], {position={x+7,y+h-7}, horizontalAnchor="left",
    verticalAnchor="top", wrapWidth=w-14}, 7, "#dbeef4")
end

local function requestState()
  if not self.pendingRead and not self.pendingCommand and not self.closed then
    self.pendingRead = world.sendEntityMessage(self.containerId, "fubeesgenetics.gqf.getState")
  end
end

local function setText(name, value)
  if self.textValues[name] ~= value then
    self.textValues[name] = value
    widget.setText(name, value)
  end
end

local customLabels = {ignore="Indifferent", eq="Equal", range="Within range"}
local traitLabels = {baseProduction="Production", droneToughness="Drone Toughness",
  droneBreedRate="Drone Breed Rate", queenBreedRate="Queen Breed Rate",
  queenLifespan="Queen Lifespan", mutationChance="Mutation Chance"}
local function numberText(value) return string.format("%.6g", value) end
local function editorVisibility(open)
  if not open then widget.blur("editorMin"); widget.blur("editorMax") end
  for _, name in ipairs(self.viewWidgets) do widget.setVisible(name, not open) end
  for _, name in ipairs(self.editorWidgets) do widget.setVisible(name, open) end
  self.helpCanvas:clear()
  self.helpVisible, self.helpKey, self.helpElapsed, self.helpMouseKnown = false, nil, 0, false
end
local function closeEditor()
  self.editing = nil
  editorVisibility(false)
end
local function showEditorMode()
  setText("editorMode", customLabels[self.editMode])
  setText("editorMinLabel", self.editMode == "eq" and "Value" or "Minimum")
  local active = self.editMode ~= "ignore"
  if not active then widget.blur("editorMin") end
  if self.editMode ~= "range" then widget.blur("editorMax") end
  widget.setVisible("editorMin", active); widget.setVisible("editorMinLabel", active)
  widget.setVisible("editorMax", self.editMode == "range"); widget.setVisible("editorMaxLabel", self.editMode == "range")
end

local function render(state)
  if type(state) ~= "table" then return end
  self.state = state
  self.rendering = true
  local profile = state.profile or {}
  setText("family", "Family: " .. (profile.family or "—"))
  setText("subspecies", "Subspecies: " .. (profile.subspeciesName or "—"))
  for _, trait in ipairs(traits) do
    local entry = state.traits[trait]
    local display = "—"
    if entry.referenceDisplay ~= nil then
      display = trait == "mutationChance" and string.format("%.2f%%", entry.referenceDisplay)
        or tostring(entry.referenceDisplay)
    end
    if entry.target and (entry.mode == "eq" or entry.mode == "range") then
      display = entry.mode == "eq" and ("=" .. numberText(entry.target.minDisplay))
        or (numberText(entry.target.minDisplay) .. ".." .. numberText(entry.target.maxDisplay))
      if trait == "mutationChance" then display = display .. "%" end
    end
    setText(trait .. "Reference", display)
    local selected = modeToId[entry.mode]
    if self.modeValues[trait] ~= selected then
      widget.setSelectedOption(trait .. "Modes", selected)
      self.modeValues[trait] = selected
    end
  end
  setText("status", "Status: " .. (statuses[state.operationalStatus] or "—"))
  setText("lastResult", "Last result: " .. (results[state.lastResult] or "—"))
  local modeCaption = state.referenceMode == "gradual" and "Gradual" or "Aggressive"
  if self.referenceModeCaption ~= modeCaption then
    self.referenceModeCaption = modeCaption
    widget.setText("referenceMode", modeCaption)
  end
  self.rendering = false
end

local function receive(promise)
  if promise:succeeded() then
    local state = promise:result()
    if type(state) ~= "table" or type(state.traits) ~= "table" then
      setText("status", "Status: Connection unavailable; retrying...")
      if self.applying then self.applying = false; setText("editorError", "Invalid reply. Check the confirmed state before retrying.") end
      return false
    end
    render(state)
    if self.applying then
      self.applying = false
      if state.commandAccepted then closeEditor()
      else setText("editorError", state.commandError or "Target was not changed.") end
    end
    return true
  else
    setText("status", "Status: Connection unavailable; retrying...")
    if self.applying then
      self.applying = false
      setText("editorError", "Reply unavailable. Check the confirmed state before retrying.")
    end
  end
end

local function command(name, ...)
  if self.closed or self.pendingCommand then return false end
  self.discardRead = self.pendingRead ~= nil
  self.pendingCommand = world.sendEntityMessage(self.containerId, name, ...)
  return true
end

function init()
  self = {containerId = pane.containerEntityId(),
    elapsed = 0, rendering = false, traitByWidget = {}, textValues = {}, modeValues = {}}
  self.helpCanvas = widget.bindCanvas("helpCanvas")
  self.helpSize = config.getParameter("gui").helpCanvas.size
  self.helpTexts, self.helpRegions = config.getParameter("helpTexts"), config.getParameter("helpRegions")
  self.helpElapsed = 0
  self.viewWidgets, self.editorWidgets = config.getParameter("criterionViewWidgets"), config.getParameter("criterionEditorWidgets")
  self.traitByEdit = {}
  for _, trait in ipairs(traits) do
    self.traitByWidget[trait .. "Modes"], self.traitByEdit[trait .. "Edit"] = trait, trait
  end
  if world.entityExists(self.containerId) then requestState() end
end

local function alive()
  if self.closed then return false end
  if world.entityExists(self.containerId) then return true end
  self.closed, self.state, self.pendingRead, self.pendingCommand = true, nil, nil, nil
  self.helpCanvas:clear()
  for _, trait in ipairs(traits) do setText(trait .. "Reference", "—") end
  setText("family", "Family: —")
  setText("subspecies", "Subspecies: —")
  setText("lastResult", "Last result: —")
  setText("status", "Status: Machine unavailable")
  pane.dismiss()
  return false
end

function update(dt)
  if not alive() then return end
  updateHelp(dt)
  if self.pendingRead and self.pendingRead:finished() then
    local promise = self.pendingRead
    self.pendingRead = nil
    if not self.discardRead and not self.pendingCommand then receive(promise) end
    self.discardRead = false
  end
  local completed = false
  if self.pendingCommand and self.pendingCommand:finished() then
    local promise = self.pendingCommand
    self.pendingCommand = nil
    local succeeded = receive(promise)
    self.elapsed = 0
    -- A successful command already returned the authoritative state. Only a
    -- failed command needs an immediate recovery read.
    if not succeeded then requestState() end
    completed = true
  end
  if not completed then self.elapsed = self.elapsed + dt end
  if self.elapsed >= fubeesFilter.pollInterval then
    self.elapsed = self.elapsed % fubeesFilter.pollInterval
    requestState()
  end
end

function modeChanged(widgetName, widgetData)
  if self.rendering or not alive() then return end
  -- Native radio callbacks identify the numeric child, not its parent group.
  local groupName = type(widgetData) == "table" and widgetData.modeGroup or widgetName
  local trait = self.traitByWidget[groupName]
  if not trait then return end
  local selected = widget.getSelectedOption(groupName)
  -- Restore the confirmed selection until the server replies with authority.
  self.rendering = true
  widget.setSelectedOption(groupName, self.state and modeToId[self.state.traits[trait].mode] or 0)
  self.rendering = false
  if self.state and idToMode[selected] then
    local mode = idToMode[selected]
    if selected == 2 then mode = self.state.traits[trait].customMode or "ignore" end
    command("fubeesgenetics.gqf.setMode", trait, mode)
  end
end

function resetProfile()
  if not alive() then return end
  command("fubeesgenetics.gqf.resetProfile")
end

function toggleReferenceMode()
  if not alive() then return end
  command("fubeesgenetics.gqf.toggleReferenceMode")
end

function editCriterion(widgetName, widgetData)
  if not alive() or not self.state or self.pendingCommand then return end
  local trait = type(widgetData) == "table" and widgetData.trait or self.traitByEdit[widgetName]
  if type(trait) ~= "string" or not fubeesFilter.traitSet[trait] then return end
  local entry = self.state.traits[trait]
  self.editing, self.editMode = trait, entry.customMode or "ignore"
  editorVisibility(true)
  setText("editorTitle", traitLabels[trait])
  setText("editorError", "")
  -- Editable text is not a rendering cache: cancelled drafts must not leak
  -- into the next opening, and passive snapshots must never overwrite typing.
  widget.setText("editorMin", numberText(entry.target and entry.target.minDisplay or entry.referenceDisplay or 0))
  widget.setText("editorMax", numberText(entry.target and entry.target.maxDisplay or entry.referenceDisplay or 0))
  showEditorMode()
end
function cycleCustomMode()
  if not self.editing or self.pendingCommand then return end
  self.editMode = ({ignore="eq", eq="range", range="ignore"})[self.editMode]
  setText("editorError", "")
  showEditorMode()
end
function editorChanged()
  if self and self.editing then setText("editorError", "") end
end
function applyCustom()
  if not self.editing or not alive() or self.pendingCommand then return end
  local minimum, maximum
  if self.editMode ~= "ignore" then
    minimum = tonumber(widget.getText("editorMin"))
    maximum = self.editMode == "eq" and minimum or tonumber(widget.getText("editorMax"))
    if not minimum or not maximum or minimum ~= minimum or maximum ~= maximum
      or math.abs(minimum) == math.huge or math.abs(maximum) == math.huge then
      setText("editorError", "Enter finite numeric values before applying."); return
    end
  end
  self.applying = command("fubeesgenetics.gqf.configureTrait", self.editing, self.editMode, minimum, maximum)
end
function cancelCustom()
  if not self.editing or self.pendingCommand then return end
  closeEditor()
end
