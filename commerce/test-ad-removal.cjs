"use strict";
// Test-only reference implementation. No SDK, external request, store purchase, identifiers or persistence.
const deepFreeze = value => { if (value && typeof value === "object") { for (const child of Object.values(value)) deepFreeze(child); Object.freeze(value); } return value; };
const manifest = deepFreeze(require("./ad-removal-manifest.json"));
const candidates = manifest.variants;
const deny = reason => ({mayInitTestProvider:false, mayRequestTestAd:false, mayShowTestBanner:false, mayOfferMockRemoval:false, mayRestoreMockPurchase:false, reason});

function validScope(scope) {
  if (!scope || typeof scope !== "object") return false;
  const row = candidates[scope.variant];
  return row?.status === "test_candidate" && row.store === scope.store &&
    row.productId === scope.productId && Number.isSafeInteger(scope.epoch) && scope.epoch >= 0;
}
const sameScope = (a,b) => validScope(a) && validScope(b) && a.variant === b.variant &&
  a.store === b.store && a.productId === b.productId && a.epoch === b.epoch;

function entitlement(scope, rememberedPaid = false) {
  if (!validScope(scope)) return {scope:null,state:"unknown",fresh:false,rememberedPaid:false};
  return {scope:{variant:scope.variant,store:scope.store,productId:scope.productId,epoch:scope.epoch},
    state:rememberedPaid === true ? "paid_cached" : "unknown",
    fresh:false, rememberedPaid:rememberedPaid === true};
}
// Inputs to the reducer represent adapter-verified facts, not a receipt verifier.
// A local cache may suppress ads but cannot grant a real paid entitlement.
// Never put a store account identifier, receipt, token or user data into this state.
function transition(current,event) {
  if (!current || !event || typeof event !== "object") return current;
  if (event.type === "account_changed") {
    const next = event.scope;
    // An account change invalidates previous async results, including same-product callbacks.
    return validScope(next) && validScope(current.scope) &&
      next.variant === current.scope.variant && next.store === current.scope.store &&
      next.productId === current.scope.productId && next.epoch > current.scope.epoch
      ? entitlement(next) : entitlement(null);
  }
  if (!sameScope(current.scope,event.scope)) return current;
  const update = (state,fresh=false,rememberedPaid=current.rememberedPaid===true) =>
    ({...current,state,fresh,rememberedPaid});
  const closed = state => update(current.rememberedPaid ? "paid_cached" : state);
  switch (event.type) {
    case "verified_paid":
      if (event.verified !== true || event.revoked !== false ||
          (current.scope.store === "google_play" && (event.purchaseState !== "PURCHASED" || event.acknowledged !== true)))
        return closed("unverified");
      return update("verified_paid",true,true);
    case "verified_free":
      // A missing/not-yet-loaded transaction cannot override a remembered purchase.
      if (event.verified !== true || event.complete !== true || event.online !== true)
        return closed("unverified");
      return current.rememberedPaid ? closed("unknown") : update("verified_free",true,false);
    case "refunded":
    case "revoked":
      return event.verified === true ? update(event.type,false,false) : closed("unverified");
    case "pending": case "cancelled": case "failure": case "unverified":
    case "restore_started": case "offline": case "foreground": case "unknown":
      return closed(event.type === "foreground" || event.type === "offline" ? "unknown" : event.type);
    default: return closed("unknown");
  }
}

function decide(input) {
  if (!input || typeof input !== "object" || !validScope(input.scope)) return deny("unapproved_variant_or_scope");
  const row = candidates[input.scope.variant];
  // There is intentionally no production path, even if a caller supplies production-like IDs.
  if (input.mode !== "test" || input.distribution !== "test_store" || input.explicitTestOptIn !== true)
    return deny("disabled_build");
  if (!row.devices.includes(input.device) || input.audience !== "approved_test" || input.foreground !== true)
    return deny("unsupported_device_or_audience");
  if (input.workflowActive !== false || input.purchaseInProgress !== false || input.online !== true)
    return deny("busy_or_offline");
  const isPlacement = input.placement === row.placement;
  // Restore is an explicit user action in idle Settings, independent of advertising consent.
  const mayRestoreMockPurchase = input.placement === "settings_idle" && input.userRequestedRestore === true;
  const out = reason => ({...deny(reason),mayRestoreMockPurchase});
  if (!isPlacement || input.completedFirstTask !== true) return out("not_an_idle_eligible_placement");
  if (!sameScope(input.scope,input.entitlement?.scope) || input.entitlement?.state !== "verified_free" ||
      input.entitlement?.fresh !== true || input.entitlement?.rememberedPaid !== false)
    return out("not_fresh_verified_free");
  if (input.consent !== "granted" || input.consentCurrent !== true || input.canRequestAds !== true)
    return out("no_current_consent");
  const providerOK = input.provider === "fake" ||
    (input.provider === "official_test" && input.officialTestVerified === true);
  if (!providerOK || !["idle","loading","ready"].includes(input.adLoadState) ||
      typeof input.providerInitialized !== "boolean") return out("unverified_test_provider_or_load_failure");
  // Loading/ready must be the result of an already initialized provider.
  if (input.adLoadState !== "idle" && !input.providerInitialized) return out("inconsistent_provider_state");
  return {
    mayInitTestProvider:input.adLoadState === "idle" && !input.providerInitialized,
    mayRequestTestAd:input.adLoadState === "idle" && input.providerInitialized,
    mayShowTestBanner:input.adLoadState === "ready" && input.providerInitialized,
    mayOfferMockRemoval:input.adLoadState === "ready" && input.providerInitialized,
    mayRestoreMockPurchase,reason:"eligible_test_only"
  };
}

// Fake lifecycle: generation tokens prevent a late result from revealing a banner after
// consent withdrawal, account switch, purchase, app hiding or an offline transition.
function createFakeDriver() {
  let generation=0,input=null,active=null,lastKey=null;
  const counters={initializations:0,requests:0,shows:0};
  function update(next) {
    const fields=["mode","distribution","explicitTestOptIn","device","audience","foreground",
      "workflowActive","purchaseInProgress","online","placement","userRequestedRestore","completedFirstTask",
      "consent","consentCurrent","canRequestAds","provider","officialTestVerified"];
    // Never retain arbitrary caller fields such as photo paths, titles or account identifiers.
    const strings={
      mode:["test","disabled","production"],distribution:["test_store","store","direct","portable","web"],
      device:["phone","tablet","mac","boox","eink"],audience:["approved_test","unknown","child"],
      placement:["library_idle","settings_idle","menu_idle"],consent:["granted","denied","unknown"],
      provider:["fake","official_test","disabled"]
    };
    const clean=Object.fromEntries(fields.map(k=>{
      const value=next?.[k];
      return [k, strings[k] ? (strings[k].includes(value)?value:null) : (typeof value==="boolean"?value:null)];
    }));
    const copyScope=s=>validScope(s)?{variant:s.variant,store:s.store,productId:s.productId,epoch:s.epoch}:null;
    clean.scope=copyScope(next?.scope);
    const ent=next?.entitlement;
    clean.entitlement=ent?{scope:copyScope(ent.scope),state:["unknown","verified_free","verified_paid","paid_cached","pending","revoked","refunded","unverified","failure","cancelled","restore_started"].includes(ent.state)?ent.state:"unknown",fresh:ent.fresh===true,rememberedPaid:ent.rememberedPaid===false?false:true}:null;
    const key=JSON.stringify(clean);
    if (key===lastKey) return active;
    lastKey=key; generation++; input={...clean,providerInitialized:false,adLoadState:"idle"}; active=null;
    if (input.provider!=="fake" || !decide(input).mayInitTestProvider) {
      input.provider="disabled"; return null;
    }
    counters.initializations++;
    input.providerInitialized=true;
    if (!decide(input).mayRequestTestAd) return null;
    counters.requests++; input.adLoadState="loading"; active=generation;
    return generation;
  }
  function resolve(token,ok) {
    if (token!==generation || token!==active || !input) return false;
    active=null; input.adLoadState=ok === true ? "ready" : "failed";
    const visible=decide(input).mayShowTestBanner;
    if (visible) counters.shows++;
    return visible;
  }
  return {update,resolve,snapshot:()=>({...counters,decision:decide(input)})};
}
// Independent, read-only registration check; it cannot enable a provider,
// make a purchase or interpret a localized price string. The observations
// come from the owner's draft configuration and the app source contract.
function checkAppleDraft(input) {
  const reject = reason => ({matchesDraft:false, mayEnableCommerce:false, reason});
  if (!input || !validScope(input.scope)) return reject("unknown_scope");
  const row = candidates[input.scope.variant], registration = row.draftTarget;
  if (row.store !== "apple" || registration?.expectedStatus !== "registered_draft")
    return reject("not_registered_apple_draft");
  const proof = input.observedDraft;
  if (!proof || proof.productId !== row.productId ||
      input.sourceProductId !== row.productId ||
      proof.bundleId !== row.bundleId || proof.purchaseType !== row.purchaseType ||
      proof.status !== registration.expectedStatus)
    return reject("product_or_source_mismatch");
  if (proof.territory !== registration.territory ||
      proof.currency !== registration.currency ||
      proof.amount !== registration.amount ||
      proof.amount !== row.targetPriceJPY || proof.amount !== manifest.price.amount)
    return reject("draft_price_mismatch");
  // Matching registration metadata is not an entitlement or delivered benefit.
  // A caller-supplied approval cannot override the hard-off owner policy.
  if (input.benefitApproved !== true || registration.benefitApproved !== true)
    return {matchesDraft:true, mayEnableCommerce:false, reason:"benefit_not_approved"};
  return {matchesDraft:true, mayEnableCommerce:false, reason:"production_not_authorized"};
}

module.exports={manifest,validScope,sameScope,entitlement,transition,decide,createFakeDriver,checkAppleDraft};
