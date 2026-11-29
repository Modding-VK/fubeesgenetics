"""Static asset contracts; no Starbound runtime is simulated here."""
import copy
import json
from pathlib import Path
import struct
import zlib


def png_size(path):
    data = path.read_bytes()
    assert data[:8] == b'\x89PNG\r\n\x1a\n', path
    offset, pixels, size, channels, depth, palette = 8, b'', None, None, None, False
    while offset < len(data):
        length = struct.unpack('>I', data[offset:offset+4])[0]
        kind = data[offset+4:offset+8]
        payload = data[offset+8:offset+8+length]
        crc = struct.unpack('>I', data[offset+8+length:offset+12+length])[0]
        assert zlib.crc32(kind + payload) & 0xffffffff == crc, path
        if kind == b'IHDR':
            w,h,depth,color,compression,filtering,interlace = struct.unpack('>IIBBBBB',payload)
            # Indexed FU sheets may use 1/2/4-bit depth; RGBA stays 8-bit.
            if color == 3:
                assert depth in (1, 2, 4, 8) and (compression, filtering, interlace) == (0, 0, 0), path
                channels = 1
            else:
                assert depth == 8 and color == 6 and (compression, filtering, interlace) == (0, 0, 0), path
                channels = 4
            size = w, h
        elif kind == b'PLTE': palette = True
        elif kind == b'IDAT': pixels += payload
        offset += length + 12
        if kind == b'IEND': break
    assert size and depth and (channels == 4 or palette), path
    row = 1 + (size[0] * depth * channels + 7) // 8
    assert len(zlib.decompress(pixels)) == size[1] * row, path
    assert offset == len(data), path
    return size


def _png_trns_first(data):
    offset = 8
    while offset < len(data):
        length = struct.unpack('>I', data[offset:offset+4])[0]
        kind = data[offset+4:offset+8]
        payload = data[offset+8:offset+8+length]
        if kind == b'tRNS':
            assert payload, 'empty tRNS'
            return payload[0]
        offset += length + 12
        if kind == b'IEND':
            break
    raise AssertionError('PNG missing tRNS chunk')


def apply_patch(document, operations):
    result = copy.deepcopy(document)
    for op in operations:
        if isinstance(op,list):
            try: result = apply_patch(result,op)
            except AssertionError: pass
        elif op['op'] == 'test':
            key = op['path'].lstrip('/')
            match = key in result and ('value' not in op or result[key] == op['value'])
            assert not match if op.get('inverse') else match
        elif op['op'] == 'add':
            key = op['path'].lstrip('/')
            if key.endswith('/-'): result[key[:-2]].append(copy.deepcopy(op['value']))
            else: result[key] = copy.deepcopy(op['value'])
        else: raise AssertionError('Unexpected patch operation')
    return result


def check_assets(root, fu_root, native_root):
    from run_checks import asset_json
    mod = root/'FUBeesGenetics'
    count = 0
    def passed(label):
        nonlocal count
        count += 1
        print('PASS '+label)
    docs = {p:asset_json(p.read_text()) for p in mod.rglob('*') if p.suffix in {'.object','.config','.recipe','.patch','.animation','.item','.monstertype','.monsterpart'}}
    objects = [(p,d) for p,d in docs.items() if p.suffix == '.object']
    assert {d["objectName"] for _,d in objects} == {"fubeesgenetics_geneticqueenfilter", "fubeesgenetics_geneticmicroscope", "fubeesgenetics_geneticstabilizer", "fubeesgenetics_beeexchange", "fubeesgenetics_overloadapiary", "fubeesgenetics_overloadlargeapiary", "fubeesgenetics_overloadframekeeper", "fubeesgenetics_overloadtriframeapiary", "fubeesgenetics_hybridizer", "fubeesgenetics_swarmassembler"}
    path,obj = next((p,d) for p,d in objects if d["objectName"] == "fubeesgenetics_geneticqueenfilter")
    ident = 'fubeesgenetics_geneticqueenfilter'
    assert obj['objectName'] == ident and obj['objectType'] == 'container' and obj['slotCount'] == 3
    passed('S1 JSON and true three-slot container')
    microscope_ui = docs[mod/'interface/fubeesgenetics/geneticmicroscope/geneticmicroscope.config']['gui']
    microscope_grids = {name: widget['slotOffset'] for name, widget in microscope_ui.items()
                        if isinstance(widget, dict) and widget.get('type') == 'itemgrid'}
    assert microscope_grids == {'itemGrid': 0, 'itemGrid2': 1}
    swarm_object = next(d for _, d in objects if d['objectName'] == 'fubeesgenetics_swarmassembler')
    swarm_ui = docs[mod / swarm_object['uiConfig'].lstrip('/')]['gui']
    swarm_grids = {name: (widget['slotOffset'], widget['dimensions']) for name, widget in swarm_ui.items()
                   if isinstance(widget, dict) and widget.get('type') == 'itemgrid'}
    assert swarm_object['slotCount'] == 7
    assert swarm_object['openFrameIndex'] == 0 and swarm_object['frameCooldown'] == 1
    assert swarm_object['autoCloseCooldown'] == 3600
    assert all(d.get('autoCloseCooldown') == 3600 for _, d in objects if d.get('objectType') == 'container')
    assert swarm_grids == {'itemGrid': (0, [4, 1]), 'itemGrid2': (4, [2, 1]), 'outputItemGrid': (6, [1, 1])}
    swarm_orientation, = swarm_object['orientations']
    assert swarm_object['inventoryIcon'] == 'swarmassemblericon.png'
    assert swarm_orientation['dualImage'] == 'swarmassembler.png'
    assert set(map(tuple, swarm_orientation['spaces'])) == {(x, y) for x in range(8) for y in range(9)}
    swarm_dir = mod / 'objects/bees/fubeesgenetics/swarmassembler'
    assert png_size(swarm_dir / 'swarmassembler.png') == (64, 72)
    assert png_size(swarm_dir / 'swarmassemblericon.png') == (20, 20)
    assert png_size(swarm_dir / 'swarmqueenbee.png') == (14, 12)
    assert png_size(swarm_dir / 'swarmdronebee.png') == (8, 7)
    swarm_art = docs[mod / swarm_object['animation'].lstrip('/')]['animatedParts']['parts']
    assert swarm_art['shell']['properties']['image'] == '/objects/bees/fubeesgenetics/swarmassembler/swarmassembler.png'
    # Hex Press 64x72: queen/drone alcoves plus 16px pod, output and chip niches.
    # Item textures are unscaled so the real Capture Pod and A.I. Chip read.
    pod_image = swarm_art['podDisplay']['partStates']['pod']['on']['properties']['image']
    chip_image = swarm_art['chipGlow']['partStates']['chip']['on']['properties']['image']
    queen_image = swarm_art['queenGlow']['partStates']['queen']['on']['properties']['image']
    assert pod_image == '/items/throwables/capturepod.png'
    assert chip_image == '/items/generic/crafting/matterassembler/aichip.png'
    assert queen_image.endswith('/swarmqueenbee.png')
    assert 'scalenearest' not in pod_image and 'scalenearest' not in chip_image
    expected = {'shell', 'queenGlow', 'droneGlow1', 'droneGlow2', 'droneGlow3',
                'ledGlow', 'podDisplay', 'chipGlow', 'outputDisplay'}
    assert set(swarm_art) == expected
    assert swarm_art['shell']['properties'].get('zLevel', 0) == 0
    assert all(swarm_art[part]['properties']['zLevel'] >= 1 for part in expected - {'shell'})
    assert swarm_art['queenGlow']['properties']['fullbright'] is False
    assert swarm_art['droneGlow1']['properties']['fullbright'] is False
    assert swarm_art['ledGlow']['properties']['fullbright'] is True
    assert swarm_art['chipGlow']['properties']['fullbright'] is False
    ui_dir = mod / 'interface/fubeesgenetics/swarmassembler'
    assert png_size(ui_dir / 'arrow.png') == (40, 22)
    assert png_size(ui_dir / 'arrowfull.png') == (40, 22)
    assert png_size(ui_dir / 'slotpad.png') == (16, 16)
    assert swarm_ui['arrowBase']['file'] == '/interface/fubeesgenetics/swarmassembler/arrow.png'
    assert 'arrowfull.png?setcolor=ffaf4d' in swarm_ui['arrowFill']['file']
    assert 'scalenearest' not in swarm_ui['arrowFill']['file']
    for slot in range(4):
        assert swarm_ui[f'slotCover{slot}']['zlevel'] == 4
        assert swarm_ui[f'slotBee{slot}']['zlevel'] == 5
        assert swarm_ui[f'slotBee{slot}']['mouseTransparent'] is True
    pane_lua = (ui_dir / 'swarmassembler.lua').read_text()
    assert '?flipx' in pane_lua and 'containerItemAt' in pane_lua
    assert not {'queenRim', 'queenCell', 'droneCell1', 'droneCell2', 'droneCell3'} & set(swarm_art)
    assert 'on' in swarm_art['queenGlow']['partStates']['queen']
    assert 'level1' in swarm_art['droneGlow1']['partStates']['gauge']

    orientation, = obj['orientations']
    assert obj['printable'] is False and orientation['anchors'] == ['bottom']
    assert orientation['frames'] == 1 and 'image' not in orientation and 'flipImages' not in orientation
    assert set(map(tuple,orientation['spaces'])) == {(x,y) for x in range(5) for y in range(4)}
    assert png_size(path.parent/orientation['dualImage']) == (40,32)
    assert png_size(path.parent/obj['inventoryIcon']) == (20,20)
    assert not {'animation','consumeFuel','kheAA_slotLimits'} & obj.keys()
    passed('S2 static footprint, icon, non-printable and native dualImage facing')
    for p in mod.rglob('*.png'): png_size(p)
    ui_dir = mod/'interface/fubeesgenetics/geneticqueenfilter'
    native_sizes = {'header.png':(304,34), 'body.png':(304,286), 'footer.png':(304,12),
                    'dna.png':(20,20), 'close.png':(12,12), 'closehover.png':(12,12),
                    'arrowup.png':(7,7), 'arrowdown.png':(7,7)}
    native_sizes.update({name+'.png':(24,24) for name in ['approvedslot','inputslot','rejectedslot']})
    native_sizes.update({name+'.png':(18,18) for name in ['radio','radiohover','radiochecked','radiocheckedhover']})
    native_sizes.update({name+'.png':(100,20) for name in ['reset','resethover','resetpress']})
    native_sizes.update({name+'.png':(46,14) for name in ['profiletoggle','profiletogglehover','profiletogglepress']})
    native_sizes.update({name+'.png':(52,14) for name in ['profilereset','profileresethover','profileresetpress']})
    for name,size in native_sizes.items(): assert png_size(ui_dir/name) == size
    passed('S3 PNG CRC and decompressed image sizes')
    def refs(value):
        if isinstance(value,dict):
            for child in value.values(): refs(child)
        elif isinstance(value,list):
            for child in value: refs(child)
        elif isinstance(value,str) and value.startswith('/') and not value.startswith('//'):
            target = value.split(':')[0].split('?')[0]
            assert (mod/target.lstrip('/')).is_file() or (native_root/target.lstrip('/')).is_file() or (fu_root/target.lstrip('/')).is_file(), target
    refs(json.loads((mod/'_metadata').read_text()))
    refs(obj)
    ui = json.loads((mod/obj['uiConfig'].lstrip('/')).read_text())
    refs(ui)
    passed('S4 shipped object and interface paths resolve')
    gui = ui['gui']
    for name,off,x,frame in [('itemGrid',1,84,'approvedFrame'),('itemGrid2',0,140,'inputFrame'),('outputItemGrid',2,196,'rejectedFrame')]:
        assert gui[name]['type']=='itemgrid' and gui[name]['slotOffset']==off and gui[name]['position']==[x+3,38]
        assert gui[name]['dimensions']==[1,1] and gui[name]['spacing']==[19,19]
        assert gui[name]['backingImage']==''
        assert not gui[name]['showBackingImageWhenFull'] and not gui[name]['showBackingImageWhenEmpty']
        f=gui[frame]
        assert f['type']=='image' and f['position']==[x,35] and f['mouseTransparent']
        assert f['centered'] is False and f['trim'] is False
        assert f['zlevel'] < gui[name]['zlevel'] and png_size(mod/f['file'].lstrip('/'))==(24,24)
        # Native ItemSlot uses integer half-size 19//2; it must match the frame center.
        assert [v+19//2 for v in gui[name]['position']]==[v+24//2 for v in f['position']]
    passed('S5 static frames, native item centering and inventory offsets')
    for t in ['baseProduction','droneToughness','droneBreedRate','queenBreedRate','queenLifespan','mutationChance']:
        group = gui[t+'Modes']
        assert group['type']=='radioGroup' and group['callback']=='modeChanged'
        assert [b['id'] for b in group['buttons']] == [0,1,2]
        assert all(b.get('data') == {'modeGroup':t+'Modes'} for b in group['buttons'])
        assert sum(bool(b.get('selected')) for b in group['buttons']) == 1
    for w in gui.values():
        if isinstance(w,dict) and w.get('type')=='button': assert 'press' not in w and 'pressed' in w
    assert set(ui['scriptWidgetCallbacks'])=={
        'modeChanged','resetProfile','toggleReferenceMode','editCriterion',
        'cycleCustomMode','editorChanged','applyCustom','cancelCustom'}
    assert ui['gui']['referenceMode']['callback']=='toggleReferenceMode'
    assert ui['gui']['referenceMode']['position']==[188,270]
    assert ui['gui']['resetProfile']['position']==[236,270]
    assert ui['gui']['referenceMode']['fontSize']==6
    assert ui['gui']['resetProfile']['fontSize']==6
    assert png_size(mod/ui['gui']['referenceMode']['base'].lstrip('/'))==(46,14)
    assert png_size(mod/ui['gui']['resetProfile']['base'].lstrip('/'))==(52,14)
    assert gui['ignoreHeader']['value']=='Custom'
    assert all(gui[t+'Edit']['callback']=='editCriterion' for t in ['baseProduction','droneToughness','droneBreedRate','queenBreedRate','queenLifespan','mutationChance'])
    assert gui['editorMin']['type']==gui['editorMax']['type']=='textbox'
    assert all(gui[name]['visible'] is False for name in ui['criterionEditorWidgets'])
    passed('S6 exclusive selectors, callbacks and pressed artwork')
    recipe = next(d for p,d in docs.items() if p.suffix=='.recipe' and d['output']['item']==ident)
    assert {v['item']:v['count'] for v in recipe['input']} == {'aichip':2,'laserdiode':5,'skathreinforcedglass':5,'titaniumbar':10,
        'liquidhealing':10,'liquidsulphuricacid':5,'unknowngene':2}
    assert recipe['output']=={'item':ident,'count':1}
    assert set(recipe['groups'])=={'mod','beestation','tools','all','functional'}
    for name in ['aichip','skathreinforcedglass','liquidsulphuricacid','unknowngene']:
        items = [asset_json(p.read_text()) for p in (fu_root/'items').rglob('*') if p.suffix in {'.item','.liqitem'}]
        assert any(i['itemName']==name for i in items)
    passed('S7 recipe IDs quantities and station groups')
    research = docs[mod/'zb/researchTree/fubeesgenetics_bees.config']
    registry_patch = docs[mod/'zb/researchTree/data.config.patch']
    assert registry_patch == [{'op':'add','path':'/researchFiles/-','value':'/zb/researchTree/fubeesgenetics_bees.config'}]
    assert not (mod/'objects/bees/beestation/beestation.object.patch').exists()
    nodes = research['researchTree']['fu_agriculture']
    names = ['fubeesgenetics_industrial_beekeeping','fubeesgenetics_abusive_apiaries','fubeesgenetics_unethical_genetics']
    extra = ['fubeesgenetics_frame_research','fubeesgenetics_microscope_research','fubeesgenetics_stabilizer_research']
    assert nodes['bees3']['children'] == [names[0]]
    assert nodes[names[0]]['children'] == [names[1],extra[1]]
    assert nodes[names[1]]['children'] == [extra[0]]
    swarm = 'fubeesgenetics_swarm_research'
    assert nodes[extra[1]]['children'] == [extra[2]] and nodes[extra[2]]['children'] == [names[2], swarm]
    assert nodes[swarm]['unlocks'] == ['fubeesgenetics_swarmassembler'] and nodes[swarm]['children'] == []
    assert nodes[names[2]]['children'] == nodes[extra[0]]['children'] == []
    assert [nodes[name]['unlocks'] for name in names+extra] == [
        [ident,'fubeesgenetics_beeexchange'],
        ['fubeesgenetics_overloadapiary','fubeesgenetics_overloadlargeapiary'],
        ['fubeesgenetics_hybridizer'],
        ['fubeesgenetics_overloadframekeeper','fubeesgenetics_overloadtriframeapiary'],
        ['fubeesgenetics_geneticmicroscope'],['fubeesgenetics_geneticstabilizer']]
    assert research['acronyms']['fu_agriculture'] == dict(zip(['FUBI1','FUBI2','FUBI3','FUBI4','FUBI5','FUBI6','FUBI7'],names+extra+[swarm]))
    assert nodes[extra[0]]['price'] == [['fuscienceresource',1800],['fumadnessresource',60]]
    assert nodes[extra[2]]['price'] == [['fuscienceresource',2000],['fumadnessresource',100],['unknowngene',1],['isogenbar',1]]
    assert nodes[names[2]]['price'] == [['fuscienceresource',2200],['fumadnessresource',120],['redmatter',1]]
    assert png_size(mod/nodes[extra[0]]['icon'].lstrip('/')) == (16,16)
    for node_name, obj_name in [(extra[1], 'fubeesgenetics_geneticmicroscope'), (extra[2], 'fubeesgenetics_geneticstabilizer')]:
        machine = next(obj for _, obj in objects if obj['objectName'] == obj_name)
        assert nodes[node_name]['icon'] == machine['inventoryIcon']
    for name in names+extra:
        assert len(research['strings']['research'][name][1]) > 50
        assert len(nodes[name]['position']) == 2 and nodes[name]['price']
    for name in names:
        icon = nodes[name]['icon']
        assert png_size(mod/icon.lstrip('/')) == (16,16)
    passed('S8 FU Agriculture research nodes, costs, blueprints and no pickup unlock')
    c=gui['helpCanvas']
    assert c['mouseTransparent'] and not c['captureMouseEvents'] and not c['captureKeyboardEvents']
    assert ui['helpTexts']=={
        'gte':'Accept if candidate value is equal to or greater than the reference.',
        'lte':'Accept if candidate value is equal to or lower than the reference.',
        'ignore':'Custom criterion: Indifferent, Equal or Within range. Use + to configure.',
        'reference':'Adaptive reference, fixed target (=) or fixed interval (min..max). Aggressive copies the approved gene; Gradual moves at most one displayed point toward it.'}
    assert len(ui['helpRegions'])==28
    for region in ui['helpRegions']:
        assert region['key'] in ui['helpTexts']
        x1,y1,x2,y2=region['rect'];assert 0<=x1<x2<=c['size'][0] and 0<=y1<y2<=c['size'][1]
        for name in ['itemGrid','itemGrid2','outputItemGrid']:
            x,y=gui[name]['position'];assert x2<=x or x1>=x+24 or y2<=y or y1>=y+24
    passed('S9 exact help text and mouse-transparent non-capturing canvas')
    exchange_path,exchange = next((p,d) for p,d in objects if d['objectName']=='fubeesgenetics_beeexchange')
    shipper=asset_json((fu_root/'objects/generic/cropshipper/cropshipper_kheAA2.object').read_text())
    assert shipper['shortdescription']=='Terramart Shipments 3.5'
    assert exchange['objectType']=='container' and exchange['slotCount']==16 and shipper['slotCount']==40
    assert png_size(exchange_path.parent/'autorefugee-plaque.png')==(64,80)
    assert exchange['inventoryIcon']=='beeexchangeicon.png'
    assert png_size(exchange_path.parent/exchange['inventoryIcon'])==(16,16)
    assert exchange['glitchDescription'].startswith('Analytical.')
    assert [exchange[k] for k in ['kheAA_logicNode','kheAA_inDataNode','kheAA_outDataNode']]==[0,1,0]
    offset=(shipper['orientations'][0]['imagePosition'][0]-exchange['orientations'][0]['imagePosition'][0])//-8
    for key in ['inputNodes','outputNodes']:
        assert exchange[key]==[[x+offset,y] for x,y in shipper[key]]
    orientation=exchange['orientations'][0]
    assert orientation['imagePosition']==[-8,0]
    assert set(map(tuple,orientation['spaces']))=={(x,y) for x in range(6) for y in range(5)}
    assert orientation['imageLayers']==[{'image':'placement-right.png'}]
    assert 'direction' not in orientation  # preserve stored legacy facing at index zero
    assert len(exchange['orientations'])==3 and exchange['animationCenterLine']==4
    for index,direction in [(1,'right'),(2,'left')]:
        facing=exchange['orientations'][index]
        assert facing['direction']==direction and not facing.get('flipImages',False)
        assert facing['imageLayers']==[{'image':'placement-'+direction+'.png'}]
        assert facing['spaces']==orientation['spaces'] and facing['imagePosition']==[-8,0]
        assert png_size(exchange_path.parent/('placement-'+direction+'.png'))==(64,80)
    assert png_size(exchange_path.parent/'static-left.png')==(64,80)
    assert png_size(exchange_path.parent/'display-left.png')==(1408,80)
    assert json.loads((exchange_path.parent/'display-left.frames').read_text())==json.loads((exchange_path.parent/'display.frames').read_text())
    animation=docs[mod/exchange['animation'].lstrip('/')]
    refs(animation)
    assert animation['globalTagDefaults']['facingSuffix']==''
    assert animation['animatedParts']['parts']['base']['properties']['image']=='static<facingSuffix>.png'
    states=animation['animatedParts']['stateTypes']['machine']['states']
    assert states['work']['frames']==20 and states['work']['cycle']==1.25
    assert states['work']['transition']=='ready'
    assert states['work']['frameProperties']['immediateSound'][8]=='/sfx/tools/teleport_up.ogg'
    assert exchange['animationPosition']==[-8,0]
    for name in ['specimen','teleport']:
        assert png_size(exchange_path.parent/(name+'.png'))==(1344,80)
    assert png_size(exchange_path.parent/'static.png')==(64,80)
    assert animation['animatedParts']['parts']['teleport']['properties']['fullbright']
    assert states['ready']['frames']==2 and states['ready']['cycle']==0.2
    display=animation['animatedParts']['parts']['display']
    assert display['properties']['fullbright'] and display['properties']['zLevel']==3
    for state in ['ready','work']:
        assert display['partStates']['machine'][state]['properties']['image']=='display<facingSuffix>.png:'+state+'.<frame>'
    assert png_size(exchange_path.parent/'display.png')==(1408,80)
    display_names=json.loads((exchange_path.parent/'display.frames').read_text())['frameGrid']['names'][0]
    assert display_names==['ready.1','ready.2']+['work.'+str(i) for i in range(1,21)]
    for race in ['human','apex','avian','floran','glitch','hylotl','novakid','generic']:
        inspection=exchange[race+'Description']
        assert inspection.strip()
        for text in ['Upper Input: On/Off Switch','unwired = on','Lower Input: Item Network Input','Output: Item Network Output']:
            assert text in inspection,(race,text)
    assert exchange['scripts'][-1].endswith('/storagecompat.lua')
    assert exchange['itemAgingScripts'][0].endswith('/storageaging.lua')

    refs(exchange)
    assert exchange['uiConfig']=='/interface/chests/chest16.config'
    exchange_ui=json.loads((native_root/exchange['uiConfig'].lstrip('/')).read_text())
    refs(exchange_ui)
    grid=exchange_ui['gui']['itemGrid']
    assert grid['dimensions']==[4,4] and grid['spacing']==[19,19] and grid.get('slotOffset',0)==0
    assert not exchange['printable']
    passed('S10 Bee Exchange 16-slot container and native grid assets')
    exchange_recipe=next(d for p,d in docs.items() if p.suffix=='.recipe' and d['output']['item']=='fubeesgenetics_beeexchange')
    assert exchange_recipe['input']==[{'item':'beerefuge','count':1},{'item':'cropshipper_kheAA2','count':1},{'item':'aichip','count':2}]
    assert exchange_recipe['groups']==recipe['groups']
    assert exchange_recipe['output']['count']==1
    refuge=asset_json((fu_root/'objects/bees/beerefuge/beerefuge.object').read_text())
    assert refuge['objectName']=='beerefuge' and shipper['objectName']=='cropshipper_kheAA2'
    passed('S11 exact Bee Refuge/Terramart/AI Chips recipe and shared unlock')
    trade_manifest=docs[exchange_path.parent/'trades.config']
    expected={str('/'+str(p.relative_to(fu_root))) for p in (fu_root/'recipes/bees/beerefuge').rglob('*.recipe')
              if len((r:=asset_json(p.read_text()))['input'])==1 and r['input'][0]['item'].startswith('bee_')}
    assert set(trade_manifest['recipes'])==expected and len(expected)==105
    assert len(trade_manifest['recipes'])==len(set(trade_manifest['recipes']))
    passed('S12 all 105 pinned Bee Refuge trades included, no codex trades')
    from check_container_ui import check_container_ui
    check_container_ui(root, native_root)
    passed('S13 native chest layout, visible slots, exact centering and offsets 0-15')
    overload = next(d for _, d in objects if d['objectName'] == 'fubeesgenetics_overloadapiary')
    overload_large = next(d for _, d in objects if d['objectName'] == 'fubeesgenetics_overloadlargeapiary')
    framekeeper = next(d for _, d in objects if d['objectName'] == 'fubeesgenetics_overloadframekeeper')
    triframe = next(d for _, d in objects if d['objectName'] == 'fubeesgenetics_overloadtriframeapiary')
    hybridizer = next(d for _, d in objects if d['objectName'] == 'fubeesgenetics_hybridizer')
    for obj in [overload, overload_large, framekeeper, triframe, hybridizer]:
        # Bee animation parts intentionally resolve from FU, while the local
        # object/UI/recipe paths must still be checked here.
        obj_refs = copy.deepcopy(obj)
        obj_refs.pop('animationParts', None)
        refs(obj_refs)
        gui_config = docs.get(mod / obj['uiConfig'].lstrip('/')) or asset_json((fu_root / obj['uiConfig'].lstrip('/')).read_text())
        refs(gui_config)
        assert obj['powertype'] == 'input' and len(obj['inputNodes']) >= 1
        recipes = [d for p, d in docs.items() if p.suffix == '.recipe' and d['output']['item'] == obj['objectName']]
        assert len(recipes) == 1 and 'beestation' in recipes[0]['groups']
    assert overload['isn_requiredPower'] == overload_large['isn_requiredPower'] == 12
    assert framekeeper['isn_requiredPower'] == triframe['isn_requiredPower'] == 18 and hybridizer['isn_requiredPower'] == 24
    assert overload['slotCount'] == 18 and overload_large['slotCount'] == 25
    assert framekeeper['slotCount'] == 18 and triframe['slotCount'] == 26 and hybridizer['slotCount'] == 4
    assert overload_large['scripts'] == overload['scripts']
    assert framekeeper['scripts'] == overload['scripts'] and triframe['scripts'] == overload['scripts']
    for obj, output_node in [(overload, [1, 0]), (framekeeper, [1, 0]),
                             (overload_large, [4, 0]), (triframe, [4, 0])]:
        assert obj['inputNodes'] == [[0, 0], [0, 1]] and obj['outputNodes'] == [output_node]
        assert (obj['kheAA_inDataNode'], obj['kheAA_outDataNode']) == (1, 0)
        assert 'kheAA_logicNode' not in obj
    assert (overload_large['queenSlot'], overload_large['droneSlots'], overload_large['frameSlots'], overload_large['firstInventorySlot']) == (1, [2,3], [4,5], 6)
    assert overload_large['uiConfig'] == '/objects/bees/fubeesgenetics/overloadapiary/largeapiary.config'
    assert framekeeper.get('preserveFrames') is True
    assert (framekeeper['queenSlot'], framekeeper['droneSlots'], framekeeper['frameSlots'], framekeeper['firstInventorySlot']) == (1, [2], [3], 4)
    assert framekeeper['uiConfig'] == '/objects/bees/fubeesgenetics/overloadapiary/smallapiary.config'
    assert (triframe['queenSlot'], triframe['droneSlots'], triframe['frameSlots'], triframe['firstInventorySlot']) == (1, [2,3], [4,5,6], 7)
    assert triframe['uiConfig'] == '/objects/bees/fubeesgenetics/overloadapiary/triframeapiary.config'
    tri_ui = docs[mod / triframe['uiConfig'].lstrip('/')]['gui']
    assert tri_ui['itemGrid']['dimensions'] == [1, 6] and tri_ui['itemGrid2']['dimensions'] == [4, 5]
    assert tri_ui['itemGrid2']['slotOffset'] == 6 and png_size(mod / 'objects/bees/fubeesgenetics/overloadapiary/interface/triframebody.png') == (128, 139)
    passed('S14 powered objects, Bee Station recipes and all direct asset references')
    hybrid_ui = docs[mod / hybridizer['uiConfig'].lstrip('/')]
    gui = hybrid_ui['gui']
    assert 'background' in gui and gui['close']['type'] == 'button'
    assert not hybridizer['hasWindowIcon']  # own title, no duplicate native header
    assert (hybridizer['queenSlot'], hybridizer['droneSlot'], hybridizer['outputSlot'], hybridizer['bonusSlot']) == (1, 2, 4, 3)
    for offset, name, frame_name in [(0, 'itemGrid', 'itemGridFrame'), (1, 'itemGrid2', 'itemGrid2Frame'), (2, 'outputItemGrid', 'discItemGridFrame')]:
        grid, frame = gui[name], gui[frame_name]
        assert grid['slotOffset'] == offset and grid['dimensions'] == ([2, 1] if name == 'outputItemGrid' else [1, 1])
        if name == 'outputItemGrid':
            assert grid['rowSpacing'] == [91, 0] and grid['columnSpacing'] == [-72, 19]
        else:
            assert grid['spacing'] == [19, 19]
        assert grid['backingImage'] == ''
        assert not grid['showBackingImageWhenEmpty'] and not grid['showBackingImageWhenFull']
        assert frame['mouseTransparent'] and frame['zlevel'] < grid['zlevel']
        assert [v+9 for v in grid['position']] == [v+12 for v in frame['position']]
        assert png_size(mod / frame['file'].lstrip('/')) == (24, 24)
    larva_frame = gui['larvaItemGridFrame']
    assert larva_frame['position'] == [gui['outputItemGrid']['position'][0] + 88, gui['outputItemGrid']['position'][1] - 3]
    assert larva_frame['mouseTransparent'] and larva_frame['zlevel'] < gui['outputItemGrid']['zlevel']
    assert png_size(mod / larva_frame['file'].lstrip('/')) == (24, 24)
    assert not {'queenSlot', 'droneSlot', 'outputSlot', 'bonusSlot', 'bonusItemGrid'} & gui.keys()
    engine = (root / '.cache/ui-reference/openstarbound/source/frontend/StarContainerInterface.cpp').read_text()
    assert 'fetchChild<ItemGridWidget>("itemGrid")->setItemBag(m_itemBag)' in engine
    assert 'fetchChild<ItemGridWidget>("outputItemGrid")->setItemBag(m_itemBag)' in engine
    passed('S15 hybridizer native inventory callbacks, independent frames and visible window')
    for caste, tag in [('queen', 'queen'), ('youngQueen', 'youngQueen'), ('drone', 'drone')]:
        item = docs[mod / f'bees/bees/hybrid_{caste}.item']
        assert item['itemName'] == f'bee_hybrid_{caste}' and set(item['itemTags']) == {'bee', tag, 'hybrid'}
        refs(item)
    catalog = asset_json((root / 'docs/HYBRID_SPECIES_CATALOG.json').read_text())
    assert len(catalog['hybrids']) == 595 and sum(len(s['subspecies']) for s in catalog['hybrids']) == 1190
    assert not (mod / 'bees/hybridSpecies.config').exists()
    plants_path = mod / 'bees/hybridPlants.config'
    assert plants_path.stat().st_size < 4096
    assert set(docs[plants_path]) == set(catalog['production']['parents'])
    for family in catalog['production']['parents']:
        assert png_size(fu_root / f'bees/bees/{family}.png') == (84, 28)
    hybrid_sheets = {mod / f"bees/bees/{species['id']}.png" for species in catalog['hybrids']}
    assert set((mod / 'bees/bees').glob('hybrid_*_*.png')) == hybrid_sheets
    for path in hybrid_sheets:
        assert png_size(path) == (84, 28)
    frames = asset_json((fu_root / 'bees/bees/default.frames').read_text())['frameGrid']
    assert frames['size'] == [28, 28] and frames['names'] == [['drone', 'queen', 'youngQueen']]
    passed('S16 all 595 unique hybrid sheets, 35 parent sheets and three caste frames resolve')
    monster_types = {d['type'] for p, d in docs.items() if p.suffix == '.monstertype'}
    assert monster_types == {'fubeesgenetics_swarm'}
    swarm_monster = next(d for p, d in docs.items() if p.suffix == '.monstertype')
    assert swarm_monster['categories'] == ['fubeesgenetics_swarm']
    assert swarm_monster['baseParameters']['capturable'] is True
    assert swarm_monster['baseParameters']['selectedParts'] == {'body': 'fubeesgenetics_swarm'}
    swarm_dir = mod / 'monsters/fubeesgenetics/swarm'
    swarm_part = docs[swarm_dir / 'body.monsterpart']
    assert swarm_part == {
        'name': 'fubeesgenetics_swarm',
        'category': 'fubeesgenetics_swarm',
        'type': 'body',
        # Absolute path to the local sheet: relative "swarm.png" via <partImage>
        # resolved empty in-game on PAK 0a588b3 (particles only). Absolute keeps
        # selectedParts/portrait tags pointed at the same 8×4 sheet.
        'frames': {'body': '/monsters/fubeesgenetics/swarm/swarm.png'},
    }
    swarm_png = swarm_dir / 'swarm.png'
    assert png_size(swarm_png) == (192, 96)
    # Indexed FU nanoswarm sheet: palette index 0 must stay transparent (tRNS).
    # Dropping tRNS turns the clear field into an opaque white 24×24 box in-game.
    swarm_png_bytes = swarm_png.read_bytes()
    assert b'tRNS' in swarm_png_bytes, swarm_png
    assert _png_trns_first(swarm_png_bytes) == 0, swarm_png
    swarm_frames = asset_json((swarm_dir / 'swarm.frames').read_text())['frameGrid']
    assert swarm_frames['size'] == [24, 24] and swarm_frames['dimensions'] == [8, 4]
    assert swarm_frames['names'][0] == [f'idle.{i}' for i in range(1, 9)]
    swarm_anim = docs[swarm_dir / 'swarm.animation']
    body_idle = swarm_anim['animatedParts']['parts']['body']['partStates']['body']['idle']['properties']['image']
    # Hardcoded absolute sheet (not <partImage>): video 15-16-58 showed particles
    # only with partImage+relative monsterpart. Local swarm.frames still cycles.
    assert body_idle == '/monsters/fubeesgenetics/swarm/swarm.png:<aggro>idle.<frame>'
    body_states = swarm_anim['animatedParts']['stateTypes']['body']['states']
    assert all(state.get('loop') for state in body_states.values())
    assert body_states['idle']['frames'] == 8 and body_states['idle']['cycle'] == 0.5
    # Nanobot volume is mostly independent dots (hiveswarm projectiles), not the
    # body sheet. Approximate with echo parts + native particle emitters — no
    # 0.1 s hiveswarm spam (SCRIPTING_PERFORMANCE / projectile physics).
    echo_parts = ('bodyB', 'bodyC', 'bodyD', 'bodyE')
    assert set(swarm_anim['animatedParts']['parts']) == {'body', *echo_parts}
    for echo in echo_parts:
        assert swarm_anim['animatedParts']['parts'][echo]['partStates'] == (
            swarm_anim['animatedParts']['parts']['body']['partStates'])
    for state_name, expected in (
        ('aggro', 'aggro'), ('fire', 'fire'), ('fire2', 'fire2'),
    ):
        image = swarm_anim['animatedParts']['parts']['body']['partStates']['body'][state_name]['properties']['image']
        assert image == f'/monsters/fubeesgenetics/swarm/swarm.png:{expected}.<frame>', (state_name, image)
    swarm_emitters = swarm_anim['particleEmitters']
    assert swarm_emitters['swarmCloud']['active'] is True
    # Video 15-53-39: Nanobot holds dozens–100+ concurrent dots; keep cloud dense.
    assert swarm_emitters['swarmCloud']['emissionRate'] >= 60
    assert swarm_emitters['swarmHalo']['active'] is True
    assert swarm_emitters['swarmHalo']['emissionRate'] >= 20
    mote_kinds = {
        p['particle']
        for emitter in ('swarmCloud', 'swarmHalo')
        for p in swarm_emitters[emitter]['particles']
    }
    assert mote_kinds >= {
        'fubeesgenetics_swarmmote', 'fubeesgenetics_swarmfleck', 'fubeesgenetics_swarmember'
    }
    particles_dir = mod / 'particles'
    for kind in sorted(mote_kinds):
        particle = asset_json((particles_dir / f'{kind}.particle').read_text())
        assert particle['kind'] == kind
        assert particle['definition']['type'] == 'ember'
    swarm_script = (mod / 'scripts/fubeesgenetics/swarm.lua').read_text()
    assert 'animationCustom' in swarm_script and 'spawnParticle' not in swarm_script
    assert 'hoverbikedownthrust' in swarm_script
    # action-animate → aggro with animationTime one-shots ~4 frames then freezes the body
    # (and radial portrait) on the last frame. Keep the looping idle state; flip the
    # <aggro> tag while hostile so the same 8-frame cycle continues on the aggro row.
    swarm_behavior = swarm_monster['baseParameters']['behaviorConfig']
    assert swarm_behavior['foundTargetActions'] == []
    assert swarm_behavior['concurrentActions'] == [
        {'name': 'action-globaltag', 'parameters': {'tagName': 'aggro', 'tag': ''}}]
    assert swarm_behavior['concurrentHostileActions'] == [
        {'name': 'action-globaltag', 'parameters': {'tagName': 'aggro', 'tag': 'aggro'}}]
    overload_lua = (mod / 'objects/bees/fubeesgenetics/overloadapiary/overloadapiary.lua').read_text()
    assert 'function tryBeeSpawn() end' in overload_lua
    passed('S17 powered apiary has no capturable world-bee species')
    compatibility_script = '/scripts/fubeesgenetics/nativeapiary.lua'
    assert (mod / compatibility_script.lstrip('/')).is_file()
    for directory, filename in [('apiary', 'apiary'), ('apiarylarge', 'apiarylarge')]:
        patch = docs[mod / f'bees/objects/{directory}/{filename}.object.patch']
        assert patch == [{'op': 'replace', 'path': '/scripts/0', 'value': compatibility_script}]
    small = asset_json((fu_root / 'bees/objects/apiary/apiary.object').read_text())
    assert small['scripts'] == ['/bees/apiary.lua']
    assert small['objectName'] == 'normalapiary'
    assert (small['slotCount'], small['queenSlot'], small['droneSlots'], small['frameSlots'], small['firstInventorySlot']) == (12, 1, [2], [3], 4)
    # Deferred loading and real hybrid production are exercised in hybrid_test.lua.
    # Static compatibility checks must not require a particular wrapper spelling.
    passed('S18 native small and large apiaries load lineage-aware hybrid script')
    print(f'Assets: {count} test groups passed (static checks).')
