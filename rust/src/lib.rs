#![forbid(unsafe_code)]

use std::collections::BTreeMap;

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_bool(&self) -> Option<bool> {
            match self {
                JsonValue::Bool(b) => Some(*b),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\x08' => out.push_str("\\b"),
                '\x0c' => out.push_str("\\f"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }

    pub fn parse_json(input: &str) -> Result<JsonValue, String> {
        let mut parser = Parser {
            bytes: input.as_bytes(),
            pos: 0,
        };
        let val = parser.parse_value()?;
        parser.skip_ws();
        if parser.pos != parser.bytes.len() {
            return Err("Trailing characters after JSON value".to_string());
        }
        Ok(val)
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&self) -> Option<u8> {
            self.bytes.get(self.pos).copied()
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            self.skip_ws();
            match self.peek() {
                Some(b'n') => self.parse_null(),
                Some(b't') | Some(b'f') => self.parse_bool(),
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'[') => self.parse_array(),
                Some(b'{') => self.parse_object(),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                _ => Err("Unexpected token in JSON".to_string()),
            }
        }

        fn parse_null(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"null") {
                self.pos += 4;
                Ok(JsonValue::Null)
            } else {
                Err("Invalid null".to_string())
            }
        }

        fn parse_bool(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"true") {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            } else if self.bytes[self.pos..].starts_with(b"false") {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            } else {
                Err("Invalid bool".to_string())
            }
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.peek() == Some(b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.pos += 1;
                } else if matches!(b, b'.' | b'e' | b'E') {
                    is_float = true;
                    self.pos += 1;
                } else if matches!(b, b'+' | b'-') && self.pos > start {
                    let prev = self.bytes[self.pos - 1];
                    if matches!(prev, b'e' | b'E') {
                        self.pos += 1;
                    } else {
                        break;
                    }
                } else {
                    break;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|e| e.to_string())?;
            if !is_float {
                if let Ok(i) = s.parse::<i64>() {
                    return Ok(JsonValue::Int(i));
                }
            }
            let n: f64 = s.parse().map_err(|_| format!("Invalid number: {s}"))?;
            if !n.is_finite() {
                return Err(format!("Non-finite number: {s}"));
            }
            Ok(JsonValue::Float(n))
        }

        fn read_hex4(&mut self) -> Result<u16, String> {
            if self.pos + 4 > self.bytes.len() {
                return Err("Invalid \\u escape".to_string());
            }
            let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                .map_err(|e| e.to_string())?;
            let code = u16::from_str_radix(hex, 16).map_err(|e| e.to_string())?;
            self.pos += 4;
            Ok(code)
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.peek() != Some(b'"') {
                return Err("Expected '\"'".to_string());
            }
            self.pos += 1;
            let mut out = String::new();
            while self.pos < self.bytes.len() {
                let b = self.bytes[self.pos];
                self.pos += 1;
                if b == b'"' {
                    return Ok(out);
                }
                if b == b'\\' {
                    if self.pos >= self.bytes.len() {
                        return Err("Unterminated escape".to_string());
                    }
                    let esc = self.bytes[self.pos];
                    self.pos += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\x08'),
                        b'f' => out.push('\x0c'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            let code = self.read_hex4()?;
                            if (0xD800..=0xDBFF).contains(&code) {
                                if self.bytes[self.pos..].starts_with(b"\\u") {
                                    self.pos += 2;
                                    let low = self.read_hex4()?;
                                    if !(0xDC00..=0xDFFF).contains(&low) {
                                        return Err("Invalid UTF-16 surrogate pair".to_string());
                                    }
                                    let combined = 0x10000
                                        + (((code as u32 - 0xD800) << 10)
                                            | (low as u32 - 0xDC00));
                                    let ch = char::from_u32(combined)
                                        .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                    out.push(ch);
                                } else {
                                    return Err("Unpaired high surrogate".to_string());
                                }
                            } else {
                                let ch = char::from_u32(code as u32)
                                    .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                out.push(ch);
                            }
                        }
                        _ => return Err("Unsupported escape".to_string()),
                    }
                } else {
                    let start = self.pos - 1;
                    while self.pos < self.bytes.len() && self.bytes[self.pos] >= 0x80 {
                        self.pos += 1;
                    }
                    let slice = std::str::from_utf8(&self.bytes[start..self.pos])
                        .map_err(|e| e.to_string())?;
                    out.push_str(slice);
                }
            }
            Err("Unterminated string".to_string())
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut items = Vec::new();
            self.skip_ws();
            if self.peek() == Some(b']') {
                self.pos += 1;
                return Ok(JsonValue::Array(items));
            }
            loop {
                items.push(self.parse_value()?);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b']') => {
                        self.pos += 1;
                        return Ok(JsonValue::Array(items));
                    }
                    _ => return Err("Expected ',' or ']'".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut map = BTreeMap::new();
            self.skip_ws();
            if self.peek() == Some(b'}') {
                self.pos += 1;
                return Ok(JsonValue::Object(map));
            }
            loop {
                self.skip_ws();
                let key = self.parse_string()?;
                self.skip_ws();
                if self.peek() != Some(b':') {
                    return Err("Expected ':'".to_string());
                }
                self.pos += 1;
                let val = self.parse_value()?;
                map.insert(key, val);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b'}') => {
                        self.pos += 1;
                        return Ok(JsonValue::Object(map));
                    }
                    _ => return Err("Expected ',' or '}'".to_string()),
                }
            }
        }
    }
}

fn license_rank(spdx: &str) -> u8 {
    let s = spdx.trim().to_uppercase();
    if matches!(
        s.as_str(),
        "MIT" | "BSD-2-CLAUSE" | "BSD-3-CLAUSE" | "APACHE-2.0" | "ISC" | "0BSD" | "UNLICENSE"
    ) {
        0 // Permissive
    } else if matches!(s.as_str(), "MPL-2.0" | "LGPL-2.1" | "LGPL-3.0") {
        1 // Weak copyleft
    } else if matches!(
        s.as_str(),
        "GPL-2.0" | "GPL-3.0" | "AGPL-3.0" | "SSPL-1.0"
    ) {
        2 // Strong copyleft / network copyleft
    } else {
        3 // Unknown / custom
    }
}

pub fn handle_audit_kantian_licenses(
    payload: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, String> {
    let nodes_arr = payload
        .get("nodes")
        .and_then(|v| v.as_array())
        .ok_or_else(|| "nodes must be a JSON array".to_string())?;
    let policy = payload
        .get("policy")
        .and_then(|v| v.as_str())
        .unwrap_or("permissive");

    let max_allowed = match policy {
        "permissive" => 0_u8,
        "weak-copyleft" => 1_u8,
        _ => 2_u8,
    };

    let mut lic_map: BTreeMap<String, String> = BTreeMap::new();
    let mut deps_map: BTreeMap<String, Vec<String>> = BTreeMap::new();
    for item in nodes_arr {
        let obj = item
            .as_object()
            .ok_or_else(|| "Each node must be an object".to_string())?;
        let name = obj.get("name").and_then(|v| v.as_str()).unwrap_or("").trim().to_string();
        if name.is_empty() {
            continue;
        }
        let lic = obj.get("license").and_then(|v| v.as_str()).unwrap_or("UNKNOWN").trim().to_string();
        let deps = obj
            .get("deps")
            .and_then(|v| v.as_array())
            .map(|a| {
                a.iter()
                    .filter_map(|x| x.as_str().map(|s| s.trim().to_string()))
                    .filter(|s| !s.is_empty())
                    .collect()
            })
            .unwrap_or_default();
        lic_map.insert(name.clone(), lic);
        deps_map.insert(name, deps);
    }

    let mut violations = Vec::new();
    for (root_name, root_lic) in &lic_map {
        let mut stack: Vec<(String, Vec<String>)> = vec![(root_name.clone(), vec![root_name.clone()])];
        let mut visited: std::collections::BTreeSet<String> = std::collections::BTreeSet::new();
        while let Some((curr, path)) = stack.pop() {
            if !visited.insert(curr.clone()) {
                continue;
            }
            let curr_lic = lic_map.get(&curr).map(String::as_str).unwrap_or("UNKNOWN");
            let rank = license_rank(curr_lic);
            if rank > max_allowed {
                let mut v = BTreeMap::new();
                v.insert("root".to_string(), JsonValue::Str(root_name.clone()));
                v.insert("root_license".to_string(), JsonValue::Str(root_lic.clone()));
                v.insert("offending_package".to_string(), JsonValue::Str(curr.clone()));
                v.insert("offending_license".to_string(), JsonValue::Str(curr_lic.to_string()));
                v.insert(
                    "contamination_path".to_string(),
                    JsonValue::Str(path.join(" -> ")),
                );
                violations.push(JsonValue::Object(v));
            }
            if let Some(children) = deps_map.get(&curr) {
                for ch in children {
                    if !visited.contains(ch) {
                        let mut next_path = path.clone();
                        next_path.push(ch.clone());
                        stack.push((ch.clone(), next_path));
                    }
                }
            }
        }
    }

    let mut res = BTreeMap::new();
    res.insert("policy".to_string(), JsonValue::Str(policy.to_string()));
    res.insert("node_count".to_string(), JsonValue::Int(lic_map.len() as i64));
    res.insert("violation_count".to_string(), JsonValue::Int(violations.len() as i64));
    res.insert("compliant".to_string(), JsonValue::Bool(violations.is_empty()));
    res.insert("violations".to_string(), JsonValue::Array(violations));
    Ok(JsonValue::Object(res))
}

pub fn handle_score_pyrisk(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
    let deps = payload
        .get("dependencies")
        .and_then(|v| v.as_array())
        .ok_or_else(|| "dependencies must be a JSON array".to_string())?;

    let mut scored = Vec::with_capacity(deps.len());
    let mut max_risk = 0_i64;
    let mut high_risk_count = 0_i64;

    for item in deps {
        let obj = item
            .as_object()
            .ok_or_else(|| "Each dependency must be an object".to_string())?;
        let name = obj.get("name").and_then(|v| v.as_str()).unwrap_or("unknown").trim().to_string();
        let maintainers = obj.get("maintainers_count").and_then(|v| v.as_i64()).unwrap_or(1).max(0);
        let days_stale = obj.get("days_since_release").and_then(|v| v.as_i64()).unwrap_or(0).max(0);
        let pinned = obj.get("pinned").and_then(|v| v.as_bool()).unwrap_or(true);
        let depth = obj.get("transitive_depth").and_then(|v| v.as_i64()).unwrap_or(1).max(0);
        let install_hooks = obj.get("has_install_hooks").and_then(|v| v.as_bool()).unwrap_or(false);

        let mut score = 0_i64;
        if maintainers <= 1 {
            score += 30;
        } else if maintainers == 2 {
            score += 10;
        }
        if days_stale >= 730 {
            score += 25;
        } else if days_stale >= 365 {
            score += 12;
        }
        if !pinned {
            score += 20;
        }
        if install_hooks {
            score += 15;
        }
        score += (depth * 3).min(10);
        score = score.clamp(0, 100);

        if score > max_risk {
            max_risk = score;
        }
        if score >= 60 {
            high_risk_count += 1;
        }
        let tier = if score >= 60 {
            "HIGH"
        } else if score >= 30 {
            "MEDIUM"
        } else {
            "LOW"
        };

        let mut entry = BTreeMap::new();
        entry.insert("name".to_string(), JsonValue::Str(name));
        entry.insert("risk_score".to_string(), JsonValue::Int(score));
        entry.insert("risk_tier".to_string(), JsonValue::Str(tier.to_string()));
        scored.push(JsonValue::Object(entry));
    }

    let mut res = BTreeMap::new();
    res.insert("package_count".to_string(), JsonValue::Int(scored.len() as i64));
    res.insert("max_risk_score".to_string(), JsonValue::Int(max_risk));
    res.insert("high_risk_count".to_string(), JsonValue::Int(high_risk_count));
    res.insert("packages".to_string(), JsonValue::Array(scored));
    Ok(JsonValue::Object(res))
}

pub fn handle_plan_evopip_upgrades(
    payload: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, String> {
    let candidates = payload
        .get("candidates")
        .and_then(|v| v.as_array())
        .ok_or_else(|| "candidates must be a JSON array".to_string())?;

    let mut items: Vec<(String, bool, i64, Vec<String>)> = Vec::new();
    for c in candidates {
        let obj = c
            .as_object()
            .ok_or_else(|| "Each upgrade candidate must be an object".to_string())?;
        let name = obj.get("name").and_then(|v| v.as_str()).unwrap_or("").trim().to_string();
        if name.is_empty() {
            continue;
        }
        let is_major = obj.get("is_major").and_then(|v| v.as_bool()).unwrap_or(false);
        let depth = obj.get("transitive_depth").and_then(|v| v.as_i64()).unwrap_or(0);
        let deps = obj
            .get("deps")
            .and_then(|v| v.as_array())
            .map(|a| {
                a.iter()
                    .filter_map(|x| x.as_str().map(|s| s.trim().to_string()))
                    .collect()
            })
            .unwrap_or_default();
        items.push((name, is_major, depth, deps));
    }

    items.sort_by(|a, b| b.2.cmp(&a.2).then_with(|| a.1.cmp(&b.1)).then_with(|| a.0.cmp(&b.0)));

    let mut waves = Vec::new();
    let mut minor_batch = Vec::new();
    let mut wave_num = 1_i64;
    for (name, is_major, depth, _) in items {
        if is_major {
            if !minor_batch.is_empty() {
                let mut w = BTreeMap::new();
                w.insert("wave".to_string(), JsonValue::Int(wave_num));
                w.insert("kind".to_string(), JsonValue::Str("batched_minor_patch".to_string()));
                w.insert("packages".to_string(), JsonValue::Array(minor_batch));
                waves.push(JsonValue::Object(w));
                minor_batch = Vec::new();
                wave_num += 1;
            }
            let mut w = BTreeMap::new();
            w.insert("wave".to_string(), JsonValue::Int(wave_num));
            w.insert("kind".to_string(), JsonValue::Str("isolated_major_gate".to_string()));
            w.insert("packages".to_string(), JsonValue::Array(vec![JsonValue::Str(name)]));
            waves.push(JsonValue::Object(w));
            wave_num += 1;
        } else {
            let _ = depth;
            minor_batch.push(JsonValue::Str(name));
        }
    }
    if !minor_batch.is_empty() {
        let mut w = BTreeMap::new();
        w.insert("wave".to_string(), JsonValue::Int(wave_num));
        w.insert("kind".to_string(), JsonValue::Str("batched_minor_patch".to_string()));
        w.insert("packages".to_string(), JsonValue::Array(minor_batch));
        waves.push(JsonValue::Object(w));
    }

    let mut res = BTreeMap::new();
    res.insert("wave_count".to_string(), JsonValue::Int(waves.len() as i64));
    res.insert("waves".to_string(), JsonValue::Array(waves));
    Ok(JsonValue::Object(res))
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(true));
    map.insert("result".to_string(), result);
    JsonValue::Object(map)
}

pub fn err_response(message: &str) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(false));
    map.insert("error".to_string(), JsonValue::Str(message.to_string()));
    JsonValue::Object(map)
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(obj) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let Some(op) = obj.get("op").and_then(|v| v.as_str()) else {
        return err_response("Missing string field 'op'");
    };
    let empty = BTreeMap::new();
    let payload = obj.get("payload").and_then(|v| v.as_object()).unwrap_or(&empty);

    match op {
        "ping" => {
            let mut res = BTreeMap::new();
            res.insert("worker".to_string(), JsonValue::Str("conda-polyglot-worker".to_string()));
            res.insert("version".to_string(), JsonValue::Str(env!("CARGO_PKG_VERSION").to_string()));
            res.insert("forbid_unsafe".to_string(), JsonValue::Bool(true));
            ok_response(JsonValue::Object(res))
        }
        "audit_kantian_licenses" => match handle_audit_kantian_licenses(payload) {
            Ok(val) => ok_response(val),
            Err(e) => err_response(&e),
        },
        "score_pyrisk" => match handle_score_pyrisk(payload) {
            Ok(val) => ok_response(val),
            Err(e) => err_response(&e),
        },
        "plan_evopip_upgrades" => match handle_plan_evopip_upgrades(payload) {
            Ok(val) => ok_response(val),
            Err(e) => err_response(&e),
        },
        _ => err_response(&format!("Unknown op '{op}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_kantian_license_contamination() {
        let req = json::parse_json(
            r#"{"op":"audit_kantian_licenses","payload":{"policy":"permissive","nodes":[{"name":"app","license":"MIT","deps":["lib_a"]},{"name":"lib_a","license":"Apache-2.0","deps":["gpl_dep"]},{"name":"gpl_dep","license":"GPL-3.0","deps":[]}]}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("compliant").and_then(|v| v.as_bool()), Some(false));
        assert_eq!(res.get("violation_count").and_then(|v| v.as_i64()), Some(3));
    }

    #[test]
    fn test_pyrisk_and_evopip() {
        let req = json::parse_json(
            r#"{"op":"score_pyrisk","payload":{"dependencies":[{"name":"abandoned","maintainers_count":1,"days_since_release":900,"pinned":false,"transitive_depth":2,"has_install_hooks":true}]}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("high_risk_count").and_then(|v| v.as_i64()), Some(1));
    }
}
