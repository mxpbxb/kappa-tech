//! The Faith Shrine and Faith Energy (☆E).
//!
//! The shrine is Touhou Little Maid's shrine model in Touhou Items' own textures: onbashira, the
//! shimenawa and the holy stones of Mountain of Faith. It is the hub of faith, not a crafting
//! altar. Set it in the middle of Little Maid's altar frame, built from Touhou Items' blocks:
//!
//! - six posts of three **Holy Stone** each, two on each side that has no torii;
//! - a torii of **Onbashira** across the back: two legs of three, a beam over them six wide, two
//!   short posts on the beam and a top beam six wide.
//!
//! **One pool a player.** A shrine belongs to whoever set it down (or, if nobody did, the first
//! to right-click it), and all of a player's shrines share one pool of ☆E, kept with their other
//! energies (`energies.rs`), with no limit. The base rate, 1 ☆E a minute (worth about 400 FE;
//! nothing turns ☆E into FE), does not stack: a second shrine adds nothing, and is only there to
//! gather instead when the first isn't loaded. What is built round a shrine later adds to the
//! rate, and those additions do stack ([`bonus`]).
//!
//! **Sending.** Right-click your shrine for its menu: your faith, and a list of the players online,
//! by name only (never where they are). Pick one, set 1 to 50 ☆E every 5 ticks, and Send: it goes
//! from your pool to theirs until you Stop, leave, or run dry.
//!
//! **Light on the server.** A shrine's block entity only notes where it is, once a second. Each
//! second the shrines' owners are counted; frames are checked only when a minute is up. The pools
//! are written to disk at most every few seconds, not on every send.

use std::collections::HashMap;
use std::sync::{LazyLock, Mutex};

use mod_api::{
    BlockEntityPart, BlockEntityTickEvent, BlockEntityTicksEvent, BlockPart, Compound, Host, LevelRef,
    ServerHost, SoundSource, Tag, Text,
};

use crate::energies;

pub const SHRINE: &str = "kappa_tech:faith_shrine";
pub const POST: &str = "thkaguyamod:holy_stone";
pub const TORII: &str = "thkaguyamod:onbashira_pillar";
/// How Faith Energy is written.
pub const UNIT: &str = "☆E";
/// What a player's shrines gather each minute between them, with nothing built round them yet.
pub const BASE_PER_MINUTE: u64 = 1;
/// What one ☆E is worth in FE, for comparison only: it never becomes FE.
pub const FE_WORTH: u64 = 400;
/// The slowest and fastest sending: ☆E every 5 ticks.
pub const SEND_RATE: (u64, u64) = (1, 50);
const OWNER_HI: &str = "owner_hi";
const OWNER_LO: &str = "owner_lo";

/// The frame, as Little Maid's `altar_north` lays it out in an 8 by 8 square: x across, y up, z
/// back to front (the torii at z 7).
pub fn frame() -> Vec<([i32; 3], &'static str)> {
    let mut out = Vec::new();
    for (x, z) in [(2, 0), (5, 0), (0, 2), (7, 2), (0, 5), (7, 5)] {
        for y in 0..3 {
            out.push(([x, y, z], POST));
        }
    }
    for x in [2, 5] {
        for y in [0, 1, 2, 4] {
            out.push(([x, y, 7], TORII));
        }
    }
    for y in [3, 5] {
        for x in 1..=6 {
            out.push(([x, y, 7], TORII));
        }
    }
    out
}

/// The four places in the middle of the square where the shrine may stand.
const MIDDLE: [[i32; 2]; 4] = [[3, 3], [4, 3], [3, 4], [4, 4]];

/// `[x, z]` of the square turned `r` quarter turns.
fn turn([x, z]: [i32; 2], r: u8) -> [i32; 2] {
    match r % 4 {
        0 => [x, z],
        1 => [7 - z, x],
        2 => [7 - x, 7 - z],
        _ => [z, 7 - x],
    }
}

/// Whether `at` (the frame's place → block id) holds a whole frame round a shrine at `pos`, any
/// way round. The shrine itself is not looked at.
pub fn framed(pos: [i32; 3], at: &mut dyn FnMut([i32; 3]) -> Option<String>) -> bool {
    let frame = frame();
    for r in 0..4 {
        for middle in MIDDLE {
            let m = turn(middle, r);
            let origin = [pos[0] - m[0], pos[1], pos[2] - m[1]];
            let whole = frame.iter().all(|([x, y, z], block)| {
                let [tx, tz] = turn([*x, *z], r);
                at([origin[0] + tx, origin[1] + y, origin[2] + tz]).as_deref() == Some(*block)
            });
            if whole {
                return true;
            }
        }
    }
    false
}

/// What is built round one shrine adds to its owner's rate, and stacks across shrines. Nothing
/// can be built round them yet.
pub fn bonus(_host: &dyn ServerHost, _level: LevelRef, _pos: [i32; 3]) -> u64 {
    0
}

/// A player's minute of faith from the bonuses of their working shrines: the base once, if any
/// works, and every bonus on top.
pub fn per_minute(bonuses: &[u64]) -> u64 {
    if bonuses.is_empty() { 0 } else { BASE_PER_MINUTE + bonuses.iter().sum::<u64>() }
}

/// `1234567` as `1,234,567`.
pub fn grouped(n: u64) -> String {
    let s = n.to_string();
    let mut out = String::new();
    for (i, c) in s.chars().enumerate() {
        if i > 0 && (s.len() - i) % 3 == 0 {
            out.push(',');
        }
        out.push(c);
    }
    out
}

fn key<K: From<&'static str>>(_: &std::collections::BTreeMap<K, Tag>, k: &'static str) -> K {
    k.into()
}

/// The owner's uuid, kept as its high and low halves (`owner_hi`, `owner_lo`).
fn owner_in(nbt: &Compound) -> Option<u128> {
    match (nbt.get(&key(nbt, OWNER_HI)), nbt.get(&key(nbt, OWNER_LO))) {
        (Some(Tag::Long(hi)), Some(Tag::Long(lo))) => Some((u128::from(*hi as u64) << 64) | u128::from(*lo as u64)),
        _ => None,
    }
}

/// Who owns the shrine at `pos`.
pub fn owner_at(host: &dyn ServerHost, level: LevelRef, pos: [i32; 3]) -> Option<u128> {
    host.block_entity(level, pos).and_then(|e| e.data(host)).as_ref().and_then(owner_in)
}

fn set_owner(host: &mut dyn ServerHost, level: LevelRef, pos: [i32; 3], owner: u128) -> bool {
    let Some(entity) = host.block_entity(level, pos) else { return false };
    let mut data = entity.data(host).unwrap_or_default();
    data.insert(OWNER_HI.into(), Tag::Long((owner >> 64) as u64 as i64));
    data.insert(OWNER_LO.into(), Tag::Long(owner as u64 as i64));
    entity.replace_data(host, data).is_ok()
}

/// Where shrines were seen ticking (the block entity tick is not told its level).
static SEEN: LazyLock<Mutex<std::collections::HashSet<[i32; 3]>>> = LazyLock::new(Default::default);
/// Seconds each player has gathered toward their next minute.
static SECONDS: LazyLock<Mutex<HashMap<u128, u32>>> = LazyLock::new(Default::default);
/// Who is sending ☆E to whom, and how much every 5 ticks.
static SENDS: LazyLock<Mutex<HashMap<u128, (u128, u64)>>> = LazyLock::new(Default::default);

fn framed_at(host: &dyn ServerHost, level: LevelRef, pos: [i32; 3]) -> bool {
    framed(pos, &mut |q| if crate::is_loaded_at(host, level, q) { crate::block_at(host, level, q) } else { None })
}

fn dimensions(host: &dyn ServerHost) -> Vec<String> {
    let mut dims: Vec<String> =
        ["minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"].map(String::from).to_vec();
    for p in host.players().server_players() {
        if let Some(l) = p.level(host) {
            let d = l.dimension_id().to_owned();
            if !dims.contains(&d) {
                dims.push(d);
            }
        }
    }
    dims
}

/// Each second: each player with a shrine loaded counts a second, and at sixty their working
/// shrines (owned, in a whole frame) gather the minute. Frames are only looked at then.
pub fn tick(host: &mut dyn ServerHost) {
    refresh_viewers(host);
    let seen: Vec<[i32; 3]> = SEEN.lock().map(|s| s.iter().copied().collect()).unwrap_or_default();
    if seen.is_empty() {
        return;
    }
    let dims = dimensions(host);
    // Each owner's loaded shrines.
    let mut owned: HashMap<u128, Vec<(LevelRef, [i32; 3])>> = HashMap::new();
    let mut gone = Vec::new();
    for pos in seen {
        let mut here = false;
        for dim in &dims {
            let Some(level) = host.level(dim) else { continue };
            if !crate::is_loaded_at(host, level, pos) || crate::block_at(host, level, pos).as_deref() != Some(SHRINE) {
                continue;
            }
            here = true;
            if let Some(owner) = owner_at(host, level, pos) {
                owned.entry(owner).or_default().push((level, pos));
            }
        }
        if !here {
            gone.push(pos);
        }
    }
    // A place with no loaded shrine is forgotten; its shrine is noted again once it ticks.
    if let Ok(mut s) = SEEN.lock() {
        for pos in gone {
            s.remove(&pos);
        }
    }
    if let Ok(mut s) = SECONDS.lock() {
        s.retain(|owner, _| owned.contains_key(owner));
    }
    for (owner, shrines) in owned {
        let minute = SECONDS.lock().is_ok_and(|mut s| {
            let n = s.entry(owner).or_insert(0);
            *n += 1;
            if *n >= 60 {
                *n = 0;
                true
            } else {
                false
            }
        });
        if !minute {
            continue;
        }
        let mut bonuses = Vec::new();
        let mut chime = None;
        for (level, pos) in shrines {
            if framed_at(host, level, pos) {
                bonuses.push(bonus(host, level, pos));
                chime.get_or_insert((level, pos));
            }
        }
        let gain = per_minute(&bonuses);
        if gain > 0 {
            energies::add_faith(host, owner, gain);
        }
        if let Some((level, pos)) = chime {
            let at = pos.map(|v| f64::from(v) + 0.5);
            level.play_sound(host, "minecraft:block.amethyst_block.chime", at, SoundSource::Blocks, 0.6, 1.4);
        }
    }
}

/// Every 5 ticks: each sender's ☆E on its way. A sender who left or ran dry stops.
pub fn send_tick(host: &mut dyn ServerHost) {
    let sends: Vec<(u128, (u128, u64))> = SENDS.lock().map(|s| s.iter().map(|(k, v)| (*k, *v)).collect()).unwrap_or_default();
    for (from, (to, rate)) in sends {
        let online = host.player(from).is_some();
        let moved = if online { energies::move_faith(host, from, to, rate) } else { 0 };
        if moved == 0 {
            if let Ok(mut s) = SENDS.lock() {
                s.remove(&from);
            }
            if online {
                tell(host, from, format!("Your faith ran out: sending stopped."));
            }
        }
    }
}

fn tell(host: &mut dyn ServerHost, player: u128, line: String) {
    if let Some(p) = host.player(player) {
        let _ = p.tell(host, Text::literal(line));
    }
}

fn name_of(host: &dyn ServerHost, player: u128) -> String {
    host.player(player).and_then(|p| p.name(host)).unwrap_or_else(|| "another player".to_owned())
}

/// What a click on a shrine says, for `viewer`.
pub fn status(faith: u64, framed: bool, owner: Option<&str>) -> String {
    match (owner, framed) {
        (Some(other), _) => format!("Faith Shrine of {other}"),
        (None, true) => format!("Faith Shrine: your faith {} {UNIT} · gathering", grouped(faith)),
        (None, false) => format!("Faith Shrine: your faith {} {UNIT} · its frame isn't whole: see the Kappa Guide", grouped(faith)),
    }
}

/// A right-click on a block: a shrine says how it is, and is claimed by the first to click it if
/// nobody set it down; a shrine in hand is set down as the clicker's (unless sneaking on another
/// shrine, which places it too).
pub fn click_block(host: &mut dyn ServerHost, click: &mod_api::BlockClick<'_>) -> Option<()> {
    let player = host.player(click.player)?;
    let level = player.level(host)?;
    let here = level.block(host, click.pos)?.id(host);
    let sneaking = player.is_secondary_use_active(host) == Some(true);
    if here == SHRINE && !(sneaking && click.stack.is_some()) {
        if crate::fresh_click(click.player) {
            let owner = match owner_at(host, level, click.pos) {
                Some(o) => o,
                None => {
                    set_owner(host, level, click.pos, click.player);
                    click.player
                }
            };
            if owner == click.player {
                if let Some(entity) = host.block_entity(level, click.pos)
                    && player.open_menu(host, entity).is_ok()
                {
                    opened(host, click.player);
                }
                let framed = framed_at(host, level, click.pos);
                if !framed {
                    let line = status(energies::of(host, click.player).faith, false, None);
                    let _ = player.action_bar(host, Text::literal(line));
                }
            } else {
                let line = status(0, true, Some(&name_of(host, owner)));
                let _ = player.action_bar(host, Text::literal(line));
            }
        }
        return Some(());
    }
    // A shrine in hand set down: it becomes the clicker's.
    let stack = click.stack?;
    if stack.item().id(host) != SHRINE || crate::machines::Kind::of_block(&here).is_some() {
        return None;
    }
    let face = click.hit.face;
    let target = [click.pos[0] + face[0], click.pos[1] + face[1], click.pos[2] + face[2]];
    let air = level.block(host, target)?.id(host);
    if !matches!(air.as_str(), "minecraft:air" | "minecraft:cave_air" | "minecraft:void_air") {
        return None;
    }
    if !crate::fresh_click(click.player) {
        return Some(());
    }
    let state = host.block_state_id(SHRINE)?;
    player.place_block(host, level, target, state, true).ok()?;
    set_owner(host, level, target, click.player);
    if player.has_infinite_materials(host) != Some(true) {
        let slot = if click.hand == mod_api::Hand::Off { 40 } else { player.selected_slot(host)? as u32 };
        let _ = player.set_inventory_slot(host, slot, stack.clone().shrink(1));
    }
    level.play_sound(host, "minecraft:block.wood.place", target.map(|v| f64::from(v) + 0.5), SoundSource::Blocks, 1.0, 1.0);
    Some(())
}

/// The shrine item's tooltip.
pub fn item_lines() -> Vec<String> {
    vec![
        format!("§7Your hub of faith. In the middle of its frame it gathers {BASE_PER_MINUTE} {UNIT} a minute"),
        "§7All your shrines share one pool; more shrines don't gather faster".to_owned(),
        format!("§8One {UNIT} is worth about {FE_WORTH} FE, but never becomes FE"),
    ]
}

// ---- The shrine's menu: your faith, and sending it to another player's pool ----

/// The shrine's menu.
pub const MENU: &str = "kappa_tech:faith_shrine";
/// The menu's view, server to client.
pub const VIEW_PAYLOAD: &str = "kappa_tech:faith_view";
/// Names on one page of the send list.
pub const ROWS: usize = 4;

/// One player looking at a shrine's menu: whom they picked, the rate they set, the page.
#[derive(Clone, Copy, Debug, Default)]
struct Viewer {
    picked: Option<u128>,
    rate: u64,
    page: usize,
}

static VIEWERS: LazyLock<Mutex<HashMap<u128, Viewer>>> = LazyLock::new(Default::default);

/// The menu's own slot: one, hidden.
pub fn container() -> mod_api::ModContainer {
    mod_api::ModContainer { slots: 1, faces: Default::default(), inputs: vec![], outputs: vec![], menu: Some(MENU.to_owned()) }
}

/// The players `me` can send to: everyone else online, by name.
fn others(host: &dyn ServerHost, me: u128) -> Vec<(u128, String)> {
    let mut out: Vec<(u128, String)> = host
        .players()
        .server_players()
        .into_iter()
        .filter(|p| p.uuid() != me)
        .map(|p| (p.uuid(), p.name(host).unwrap_or_default()))
        .collect();
    out.sort_by(|a, b| a.1.to_lowercase().cmp(&b.1.to_lowercase()));
    out
}

/// What the client is told, one line each: `faith rate page pages picked_row send_rate
/// send_name`, then the page's names. Names only: never where anyone is.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct View {
    pub faith: u64,
    pub rate: u64,
    pub page: usize,
    pub pages: usize,
    pub picked_row: Option<usize>,
    pub sending: Option<(u64, String)>,
    pub names: Vec<String>,
}

impl View {
    pub fn encode(&self) -> Vec<u8> {
        let clean = |s: &str| s.replace(['\t', '\n'], " ");
        let (send_rate, send_name) = self.sending.as_ref().map_or((0, String::new()), |(r, n)| (*r, clean(n)));
        let mut text = format!(
            "{}\t{}\t{}\t{}\t{}\t{}\t{}",
            self.faith,
            self.rate,
            self.page,
            self.pages,
            self.picked_row.map_or(-1, |r| r as i64),
            send_rate,
            send_name
        );
        for n in &self.names {
            text.push('\n');
            text += &clean(n);
        }
        text.into_bytes()
    }

    pub fn decode(bytes: &[u8]) -> Option<Self> {
        let text = std::str::from_utf8(bytes).ok()?;
        let mut lines = text.split('\n');
        let head: Vec<&str> = lines.next()?.split('\t').collect();
        let [faith, rate, page, pages, row, send_rate, send_name] = head.as_slice() else { return None };
        let send_rate: u64 = send_rate.parse().ok()?;
        let row: i64 = row.parse().ok()?;
        Some(Self {
            faith: faith.parse().ok()?,
            rate: rate.parse().ok()?,
            page: page.parse().ok()?,
            pages: pages.parse().ok()?,
            picked_row: usize::try_from(row).ok(),
            sending: (send_rate > 0).then(|| (send_rate, (*send_name).to_owned())),
            names: lines.map(str::to_owned).collect(),
        })
    }
}

fn view_for(host: &dyn ServerHost, me: u128, v: &Viewer) -> View {
    let list = others(host, me);
    let pages = list.len().div_ceil(ROWS).max(1);
    let page = v.page.min(pages - 1);
    let shown = &list[(page * ROWS).min(list.len())..((page + 1) * ROWS).min(list.len())];
    let sending = SENDS.lock().ok().and_then(|s| s.get(&me).copied()).map(|(to, r)| (r, name_of(host, to)));
    View {
        faith: energies::of(host, me).faith,
        rate: v.rate,
        page,
        pages,
        picked_row: shown.iter().position(|(u, _)| Some(*u) == v.picked),
        sending,
        names: shown.iter().map(|(_, n)| n.clone()).collect(),
    }
}

fn send_view(host: &mut dyn ServerHost, me: u128) {
    let Some(v) = VIEWERS.lock().ok().and_then(|s| s.get(&me).copied()) else { return };
    let bytes = view_for(host, me, &v).encode();
    if let Some(p) = host.player(me) {
        let _ = p.send_payload(host, &mod_api::PayloadId(VIEW_PAYLOAD.into()), mod_api::PayloadBytes(bytes));
    }
}

/// `player` opened a shrine's menu.
fn opened(host: &mut dyn ServerHost, player: u128) {
    if let Ok(mut s) = VIEWERS.lock() {
        let rate = SENDS.lock().ok().and_then(|s| s.get(&player).map(|(_, r)| *r)).unwrap_or(SEND_RATE.0);
        s.insert(player, Viewer { picked: None, rate, page: 0 });
    }
    send_view(host, player);
}

/// Each second: the open menus told the faith again; closed ones forgotten.
fn refresh_viewers(host: &mut dyn ServerHost) {
    let viewers: Vec<u128> = VIEWERS.lock().map(|s| s.keys().copied().collect()).unwrap_or_default();
    for me in viewers {
        let open = host
            .player(me)
            .and_then(|p| p.container_menu(host))
            .and_then(|m| m.kind(host))
            .flatten()
            .as_deref()
            == Some(MENU);
        if open {
            send_view(host, me);
        } else if let Ok(mut s) = VIEWERS.lock() {
            s.remove(&me);
        }
    }
}

// The menu's buttons.
const RATE_DOWN: i32 = 1;
const RATE_UP: i32 = 2;
const RATE_DOWN_10: i32 = 3;
const RATE_UP_10: i32 = 4;
const SEND: i32 = 5;
const STOP: i32 = 6;
const PAGE_BACK: i32 = 7;
const PAGE_ON: i32 = 8;
const PICK: i32 = 100;

/// A button pressed on the menu.
pub fn button(host: &mut dyn ServerHost, me: u128, id: i32) {
    let Some(mut v) = VIEWERS.lock().ok().and_then(|s| s.get(&me).copied()) else { return };
    let (low, high) = SEND_RATE;
    match id {
        RATE_DOWN => v.rate = v.rate.saturating_sub(1).max(low),
        RATE_UP => v.rate = (v.rate + 1).min(high),
        RATE_DOWN_10 => v.rate = v.rate.saturating_sub(10).max(low),
        RATE_UP_10 => v.rate = (v.rate + 10).min(high),
        PAGE_BACK => v.page = v.page.saturating_sub(1),
        PAGE_ON => v.page += 1,
        STOP => {
            if let Ok(mut s) = SENDS.lock() {
                s.remove(&me);
            }
        }
        SEND => {
            if let Some(to) = v.picked
                && to != me
                && let Some(rate) = send_rate(v.rate as i64)
                && let Ok(mut s) = SENDS.lock()
            {
                s.insert(me, (to, rate));
            }
        }
        n if (PICK..PICK + ROWS as i32).contains(&n) => {
            let list = others(host, me);
            let pages = list.len().div_ceil(ROWS).max(1);
            let page = v.page.min(pages - 1);
            if let Some((u, _)) = list.get(page * ROWS + (n - PICK) as usize) {
                v.picked = Some(*u);
            }
        }
        _ => return,
    }
    if let Ok(mut s) = VIEWERS.lock() {
        s.insert(me, v);
    }
    send_view(host, me);
}

/// What a sending rate becomes: `None` outside 1 to 50.
pub fn send_rate(typed: i64) -> Option<u64> {
    u64::try_from(typed).ok().filter(|r| (SEND_RATE.0..=SEND_RATE.1).contains(r))
}

// ---- The menu on the client ----

static CLIENT_VIEW: LazyLock<Mutex<View>> = LazyLock::new(Default::default);

/// The view, from the server.
pub fn receive_view(bytes: &[u8]) {
    if let Some(v) = View::decode(bytes)
        && let Ok(mut c) = CLIENT_VIEW.lock()
    {
        *c = v;
    }
}

const W: f32 = 176.0;
const H: f32 = 186.0;
const INVENTORY_Y: f32 = 104.0;
const LIST: [f32; 4] = [8.0, 42.0, 100.0, 46.0];
const BACK: [f32; 4] = [110.0, 42.0, 11.0, 11.0];
const ON: [f32; 4] = [110.0, 77.0, 11.0, 11.0];
const MINUS: [f32; 4] = [124.0, 54.0, 13.0, 12.0];
const PLUS: [f32; 4] = [155.0, 54.0, 13.0, 12.0];
const GO: [f32; 4] = [124.0, 72.0, 44.0, 14.0];

fn over(at: [f32; 2], r: [f32; 4]) -> bool {
    crate::gui_kit::over(at, r)
}

pub fn screen() -> mod_api::Screen {
    mod_api::Screen {
        width: W,
        height: H,
        slots: vec![None],
        inventory_y: INVENTORY_Y,
        inventory_x: 8.0,
        own_labels: true,
        own_background: true,
        recipe_book: None,
        recipe_book_toggle: None,
    }
}

fn button_box(gui: &mut crate::gui_kit::Gui<'_>, r: [f32; 4], label: &str, argb: u32) {
    gui.frame(r[0], r[1], r[2], r[3]);
    gui.text(label, r[0] + 3.0, r[1] + (r[3] - 8.0) / 2.0, argb);
}

pub fn draw(host: &dyn mod_api::ClientHost, event: &mut mod_api::ScreenDrawEvent<'_>) {
    let v = CLIENT_VIEW.lock().map(|v| v.clone()).unwrap_or_default();
    let mut gui = crate::gui_kit::Gui::new(&mut *event.draw, event.origin);
    gui.panel(W, H);
    gui.title("Faith Shrine", W);
    gui.label("Inventory", 8.0, INVENTORY_Y - 12.0);
    gui.inventory_slots(8.0, INVENTORY_Y);
    gui.inner_screen(8.0, 16.0, 160.0, 24.0);
    gui.screen_text(&format!("Your faith: {} {UNIT}", grouped(v.faith)), 12.0, 19.0);
    let line = match &v.sending {
        Some((rate, name)) => format!("Sending {rate} {UNIT} / 5 ticks to {name}"),
        None => "Not sending".to_owned(),
    };
    gui.screen_text(&line, 12.0, 30.0);
    // The players to send to, by name.
    gui.inner_screen(LIST[0], LIST[1], LIST[2], LIST[3]);
    if v.names.is_empty() {
        gui.screen_text("No one else online", LIST[0] + 4.0, LIST[1] + 4.0);
    }
    for (i, name) in v.names.iter().enumerate() {
        let picked = v.picked_row == Some(i);
        let shown = if picked { format!("> {name}") } else { name.clone() };
        gui.text(&shown, LIST[0] + 4.0, LIST[1] + 3.0 + 11.0 * i as f32, if picked { 0xFFFF_E060 } else { 0xFFE0_E0E0 });
    }
    if v.pages > 1 {
        button_box(&mut gui, BACK, "<", 0xFFFF_FFFF);
        button_box(&mut gui, ON, ">", 0xFFFF_FFFF);
        gui.text(&format!("{}/{}", v.page + 1, v.pages), 109.0, 61.0, 0xFF40_4040);
    }
    // The rate, 1 to 50 every 5 ticks, and Send or Stop.
    gui.label(&format!("{UNIT} / 5 ticks"), 124.0, 43.0);
    button_box(&mut gui, MINUS, "-", 0xFFFF_FFFF);
    button_box(&mut gui, PLUS, "+", 0xFFFF_FFFF);
    gui.text(&v.rate.to_string(), 140.0, 56.0, 0xFF40_4040);
    let (label, colour) = if v.sending.is_some() { ("Stop", 0xFFFF_8080) } else { ("Send", 0xFF80_FF80) };
    button_box(&mut gui, GO, label, colour);
    if let Some(item) = mod_api::Identifier::parse(SHRINE).ok().and_then(|id| host.item_key(&id)) {
        gui.item(item, 152.0, 4.0);
    }
}

/// A press on the menu: the button it is on.
pub fn click(at: [f32; 2], right: bool) -> Option<i32> {
    let v = CLIENT_VIEW.lock().map(|v| v.clone()).unwrap_or_default();
    if over(at, MINUS) {
        return Some(if right { RATE_DOWN_10 } else { RATE_DOWN });
    }
    if over(at, PLUS) {
        return Some(if right { RATE_UP_10 } else { RATE_UP });
    }
    if over(at, GO) {
        return Some(if v.sending.is_some() { STOP } else { SEND });
    }
    if v.pages > 1 && over(at, BACK) {
        return Some(PAGE_BACK);
    }
    if v.pages > 1 && over(at, ON) {
        return Some(PAGE_ON);
    }
    if over(at, LIST) {
        let row = ((at[1] - LIST[1] - 2.0) / 11.0).floor();
        if row >= 0.0 && (row as usize) < v.names.len() {
            return Some(PICK + row as i32);
        }
    }
    None
}

pub fn tooltip(at: [f32; 2], lines: &mut Vec<String>) {
    if over(at, MINUS) || over(at, PLUS) {
        lines.push("§7Right-click: by 10".to_owned());
    } else if over(at, GO) {
        lines.push("§7Sends from your faith to the picked player's, until you stop it, leave, or run out".to_owned());
    }
}

pub struct ShrinePart;

#[mod_api::horizon_part]
impl BlockPart for ShrinePart {}

#[mod_api::horizon_part]
impl BlockEntityPart for ShrinePart {
    fn block_entity_ticks(&self, _: &dyn Host, event: &mut BlockEntityTicksEvent<'_>) {
        if event.block == SHRINE {
            event.ticks = true;
        }
    }

    /// Only to learn where the shrines are, once a second each (spread over the second by
    /// place); the gathering is [`tick`]'s.
    fn block_entity_tick(&self, _: &mut dyn ServerHost, event: &mut BlockEntityTickEvent<'_>) {
        *event.reply = mod_api::BlockEntityTickReply::Unchanged;
        let [x, y, z] = event.pos;
        let spread = (x ^ y.wrapping_mul(31) ^ z.wrapping_mul(17)).unsigned_abs() as u64;
        if (crate::ticks() + spread) % 20 != 0 {
            return;
        }
        if let Ok(mut s) = SEEN.lock() {
            s.insert(event.pos);
        }
    }

    fn screen(&self, _: &dyn Host, event: &mut mod_api::ScreenEvent<'_>) -> Option<mod_api::Screen> {
        (event.block == SHRINE).then(screen)
    }

    fn screen_draw(&self, host: &dyn mod_api::ClientHost, event: &mut mod_api::ScreenDrawEvent<'_>) {
        if event.block == SHRINE {
            draw(host, event);
        }
    }

    fn screen_click(&self, _: &dyn mod_api::ClientHost, event: &mut mod_api::ScreenClickEvent<'_>) -> Option<i32> {
        if event.block == SHRINE { click(event.at, event.right) } else { None }
    }

    fn screen_tooltip(&self, _: &dyn mod_api::ClientHost, event: &mut mod_api::ScreenTooltipEvent<'_>) {
        if event.block == SHRINE {
            tooltip(event.at, &mut event.lines);
        }
    }

    fn menu_button(&self, host: &mut dyn ServerHost, event: &mut mod_api::MenuButtonEvent<'_>) {
        button(host, event.context.player, event.context.id);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn built(origin: [i32; 3], r: u8) -> HashMap<[i32; 3], String> {
        frame()
            .into_iter()
            .map(|([x, y, z], b)| {
                let [tx, tz] = turn([x, z], r);
                ([origin[0] + tx, origin[1] + y, origin[2] + tz], b.to_owned())
            })
            .collect()
    }

    #[test]
    fn the_frame_is_little_maids_altar() {
        let f = frame();
        assert_eq!(f.iter().filter(|(_, b)| *b == POST).count(), 18);
        assert_eq!(f.iter().filter(|(_, b)| *b == TORII).count(), 20);
    }

    #[test]
    fn a_whole_frame_any_way_round_holds_a_shrine_in_its_middle() {
        for r in 0..4 {
            let world = built([10, 64, -20], r);
            for m in MIDDLE {
                let pos = [10 + m[0], 64, -20 + m[1]];
                assert!(framed(pos, &mut |q| world.get(&q).cloned()), "turn {r} middle {m:?}");
            }
            assert!(!framed([10, 64, -20], &mut |q| world.get(&q).cloned()));
            assert!(!framed([13, 65, -17], &mut |q| world.get(&q).cloned()));
        }
    }

    #[test]
    fn one_block_missing_breaks_it() {
        let mut world = built([0, 0, 0], 0);
        world.remove(&[1, 5, 7]);
        assert!(!framed([3, 0, 3], &mut |q| world.get(&q).cloned()));
    }

    #[test]
    fn more_shrines_dont_stack_but_their_bonuses_do() {
        assert_eq!(per_minute(&[]), 0);
        assert_eq!(per_minute(&[0]), 1);
        assert_eq!(per_minute(&[0, 0, 0]), 1);
        assert_eq!(per_minute(&[2, 3]), 6);
    }

    #[test]
    fn sending_is_1_to_50() {
        assert_eq!(send_rate(0), None);
        assert_eq!(send_rate(1), Some(1));
        assert_eq!(send_rate(50), Some(50));
        assert_eq!(send_rate(51), None);
        assert_eq!(send_rate(-3), None);
    }

    #[test]
    fn faith_reads_well() {
        assert_eq!(grouped(0), "0");
        assert_eq!(grouped(1234567), "1,234,567");
        assert_eq!(status(12, true, None), "Faith Shrine: your faith 12 ☆E · gathering");
        assert_eq!(status(12, true, Some("Reimu")), "Faith Shrine of Reimu");
    }

    #[test]
    fn the_menu_view_crosses_unchanged_and_names_only() {
        let v = View {
            faith: 1234,
            rate: 50,
            page: 1,
            pages: 3,
            picked_row: Some(2),
            sending: Some((7, "Sanae".to_owned())),
            names: vec!["Reimu".into(), "Marisa".into(), "Sanae".into()],
        };
        assert_eq!(View::decode(&v.encode()), Some(v));
        let none = View { pages: 1, ..View::default() };
        assert_eq!(View::decode(&none.encode()), Some(none));
    }
}
