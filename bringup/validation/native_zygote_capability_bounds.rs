// Extracted native-zygote bounding-loop regression with a mock kernel backend.
// rustc --edition=2021 native_zygote_capability_bounds.rs -o /tmp/cap-bounds
// /tmp/cap-bounds
#![allow(dead_code)]
struct Flag(u64); impl Flag { fn bits(&self)->u64 {self.0} }
#[derive(Clone,Copy)] struct Set(u64); impl Set { fn complement(self)->Self {Set((!self.0)&((1<<41)-1))} fn iter(self)->Vec<Flag> {(0..41).filter(|i|self.0&(1<<i)!=0).map(|i|Flag(1<<i)).collect()} }
#[derive(Clone,Copy)] struct Capability(u32); impl TryFrom<u32> for Capability {type Error=();fn try_from(v:u32)->Result<Self,()>{if v<41 {Ok(Self(v))} else{Err(())}}}
mod cap {
 use super::Capability;
 use std::sync::atomic::{AtomicU32,AtomicU64,Ordering::*};
 pub static MAX:AtomicU32=AtomicU32::new(38);pub static QUERIED:AtomicU64=AtomicU64::new(0);pub static DROPPED:AtomicU64=AtomicU64::new(0);
 pub fn cap_max_bits()->i32 {MAX.load(SeqCst) as i32}
 pub fn cap_within_bound(c:Capability)->Result<bool,()> {if c.0>=MAX.load(SeqCst){return Err(())}QUERIED.fetch_or(1<<c.0,SeqCst);Ok(true)}
 pub fn cap_drop_bound(c:Capability)->Result<(),()> {DROPPED.fetch_or(1<<c.0,SeqCst);Ok(())}
}
fn drop_caps(cap_bound:Set) {
        for flag in cap_bound.complement().iter() {
            // libcap probes the running kernel; newer capability constants may
            // not exist on older kernels and querying them returns EINVAL.
            if flag.bits().trailing_zeros() >= cap::cap_max_bits() as u32 {
                continue;
            }
            let cap = Capability::try_from(flag.bits().trailing_zeros()).unwrap();
            if cap::cap_within_bound(cap).expect("Failed to check capability bound") {
                cap::cap_drop_bound(cap).expect("Failed to drop capability bound");
            }
        }
}
fn main(){use std::sync::atomic::Ordering::*;for max in [38,41] {for bound in [0u64, (1<<6)|(1<<7), (1<<41)-1] {cap::MAX.store(max,SeqCst);cap::QUERIED.store(0,SeqCst);cap::DROPPED.store(0,SeqCst);drop_caps(Set(bound));let expected=((1u64<<max)-1)&!bound;assert_eq!(cap::QUERIED.load(SeqCst),expected);assert_eq!(cap::DROPPED.load(SeqCst),expected);}}println!("Actual bounding loop passes 4.19/new-kernel capability counts and empty/partial/full retained sets.");}
