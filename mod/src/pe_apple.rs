//! The PE Apple: eaten, it turns 3 levels of VEXP into 3 PE for the eater's heart in Gensokyo
//! Flight. It is refused to anyone with less than 3 VEXP. The PE is counted with the player as
//! `kappa_tech:pe_apple`, a compound with the one int `pe`, which Gensokyo Flight takes into the
//! heart. Rare in structure chests, rarer than diamonds.

use mod_api::serde_json::{Value, json};
use mod_api::{AttachmentCodec, AttachmentError, AttachmentType, Compound, Holder, ServerHost, Text};

use crate::vexp;

pub const PE_APPLE: &str = "kappa_tech:pe_apple";
/// The VEXP levels one costs, and the PE it gives.
pub const COST: u32 = 3;
pub const PE: i32 = 3;

static OWED: AttachmentType<i32> = AttachmentType {
    namespace: "kappa_tech",
    name: "pe_apple",
    default: || 0,
    codec: Some(AttachmentCodec { encode, decode }),
    copy_on_death: true,
    sync: false,
};

fn encode(pe: &i32) -> Result<Compound, AttachmentError> {
    Ok([("pe".into(), mod_api::Tag::Int(*pe))].into())
}

fn decode(data: &Compound) -> Result<i32, AttachmentError> {
    match data.get(&"pe".into()) {
        Some(mod_api::Tag::Int(n)) => Ok(*n),
        _ => Err(AttachmentError::Decode),
    }
}

/// Whether `player` may start eating one: else they are told what it needs.
pub fn may_eat(host: &mut dyn ServerHost, player: u128) -> bool {
    if vexp::of(host, player) >= COST * vexp::LEVEL {
        return true;
    }
    if let Some(p) = host.player(player) {
        let _ = p.action_bar(host, Text::literal("You need 3 VEXP to eat a PE Apple"));
    }
    false
}

/// One eaten: 3 VEXP taken, 3 PE owed to the heart.
pub fn eaten(host: &mut dyn ServerHost, player: u128) {
    if !vexp::take(host, player, COST * vexp::LEVEL) {
        return;
    }
    let owed = OWED.get_existing(host, Holder::Player(player)).ok().flatten().unwrap_or(0);
    let _ = OWED.set(host, Holder::Player(player), owed.saturating_add(PE));
}

/// The structure chests one may turn up in.
pub const CHESTS: &[&str] = &[
    "minecraft:chests/simple_dungeon",
    "minecraft:chests/abandoned_mineshaft",
    "minecraft:chests/desert_pyramid",
    "minecraft:chests/jungle_temple",
    "minecraft:chests/stronghold_corridor",
    "minecraft:chests/stronghold_crossing",
    "minecraft:chests/woodland_mansion",
    "minecraft:chests/ancient_city",
    "minecraft:chests/bastion_treasure",
    "minecraft:chests/end_city_treasure",
    "minecraft:chests/buried_treasure",
    "minecraft:chests/shipwreck_treasure",
    "minecraft:chests/ruined_portal",
    "minecraft:chests/pillager_outpost",
];

/// One chest in 40 (2.5%): rarer than diamonds in any of them.
pub const CHANCE: (u32, u32) = (1, 39);

/// Adds the apple's own pool to loot table `id`, when it is a structure chest.
pub fn add_loot(id: &str, table: &mut Value) {
    if !CHESTS.contains(&id) {
        return;
    }
    let pool = json!({
        "rolls": 1,
        "entries": [
            {"type": "minecraft:item", "name": PE_APPLE, "weight": CHANCE.0},
            {"type": "minecraft:empty", "weight": CHANCE.1}
        ]
    });
    match table.get_mut("pools").and_then(Value::as_array_mut) {
        Some(pools) => pools.push(pool),
        None => {
            if let Some(t) = table.as_object_mut() {
                t.insert("pools".into(), json!([pool]));
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn structure_chests_rarely_hold_one() {
        let mut table = json!({"type": "minecraft:chest", "pools": [{"rolls": 1, "entries": []}]});
        add_loot("minecraft:chests/simple_dungeon", &mut table);
        assert_eq!(table["pools"].as_array().unwrap().len(), 2);
        let mut village = json!({"pools": []});
        add_loot("minecraft:chests/village/village_plains_house", &mut village);
        assert!(village["pools"].as_array().unwrap().is_empty());
        assert!(f64::from(CHANCE.0) / f64::from(CHANCE.0 + CHANCE.1) < 0.05, "rarer than diamonds");
    }
}
