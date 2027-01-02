"use strict";
const {test} = require("node:test");
const assert = require("node:assert/strict");
const {manifest,entitlement,transition,decide,createFakeDriver,validScope,checkAppleDraft} = require("../commerce/test-ad-removal.cjs");
const golden=require("../commerce/test-ad-removal-vectors.json");
const output=d=>golden.outputOrder.map(k=>d[k]);
const noAds=[false,false,false,false,false];

test("test-only manifest has no live flags, unique candidate SKUs, and hard exclusions",()=>{
  assert.equal(manifest.defaultMode,"disabled");assert.equal(manifest.liveEnabled,false);
  assert.deepEqual(manifest.price,{currency:"JPY",amount:1000,kind:"target_only",storePriceVerified:false});
  const ids=new Set();
  for(const [variant,row] of Object.entries(manifest.variants)){
    assert.equal(row.liveEnabled,false,variant);
    if(row.status!=="test_candidate"){
      for(const field of ["productId","placement","targetPriceJPY","purchaseType"])assert.equal(Object.hasOwn(row,field),false,variant+":"+field);
      assert.equal(validScope({variant,store:"apple",productId:"fabricated",epoch:0}),false);
      continue;
    }
    assert.equal(row.purchaseType,"non_consumable");
    assert.equal(row.targetPriceJPY,1000);
    assert.match(row.productId,/\.removeads\.lifetime(?:\.play)?$/);
    assert.equal(ids.has(row.productId),false);ids.add(row.productId);
    const scope={variant,store:row.store,productId:row.productId,epoch:1};
    assert.equal(validScope(scope),true);
    const input={...golden.base,scope,device:row.devices[0],placement:row.placement,
      entitlement:{...golden.base.entitlement,scope},providerInitialized:true,adLoadState:"ready"};
    assert.deepEqual(output(decide(input)),[false,false,true,true,false],variant);
    assert.deepEqual(output(decide({...input,mode:"production"})),noAds,variant);
    assert.deepEqual(output(decide({...input,distribution:"direct"})),noAds,variant);
    assert.deepEqual(output(decide({...input,device:"boox"})),noAds,variant);
  }
  for(const key of ["yume","shinkoiwa"])assert.equal(manifest.variants[key].status,"excluded");
  assert.equal(manifest.variants.pobumo.status,"hold");
  assert.throws(()=>{manifest.variants.yume.status="test_candidate";},TypeError);
  assert.throws(()=>{manifest.variants.shinkoiwa.productId="fake";},TypeError);
});

for(const vector of golden.vectors) test("golden: "+vector.name,()=>{
  const input={...golden.base,...vector.patch};
  assert.deepEqual(output(decide(input)),vector.expect);
});

test("missing or malformed decision inputs never initialize a test provider",()=>{
  for(const x of [null,undefined,{},false,"test",[],{scope:{}}])assert.deepEqual(output(decide(x)),noAds);
  const base={...golden.base};
  for(const k of ["scope","mode","distribution","explicitTestOptIn","device","audience","foreground","workflowActive","purchaseInProgress","online","placement","completedFirstTask","consent","consentCurrent","canRequestAds","provider","providerInitialized","adLoadState","entitlement"]){
    const input={...base};delete input[k];assert.deepEqual(output(decide(input)),noAds,k);
  }
});

test("native adapters: verified paid/restore/offline/refund/account change protect users",()=>{
  for(const variant of ["sovo.apple","sovo.android"]){
    const row=manifest.variants[variant],scope={variant,store:row.store,productId:row.productId,epoch:1};
    const event=(type,patch={})=>({type,scope,...patch});
    let state=entitlement(scope);
    assert.equal(state.state,"unknown");
    state=transition(state,event("verified_free",{verified:true,complete:true,online:true}));
    assert.equal(state.state,"verified_free");assert.equal(state.fresh,true);
    state=transition(state,event("pending"));
    assert.equal(state.state,"pending");assert.equal(state.fresh,false);
    state=transition(state,event("cancelled"));
    assert.equal(state.state,"cancelled");
    state=transition(state,event("verified_paid",{verified:false,revoked:false,purchaseState:"PURCHASED",acknowledged:true}));
    assert.equal(state.state,"unverified");
    if(row.store==="google_play"){
      state=transition(state,event("verified_paid",{verified:true,revoked:false,purchaseState:"PURCHASED",acknowledged:false}));
      assert.equal(state.state,"unverified");
      state=transition(state,event("verified_paid",{verified:true,revoked:false,purchaseState:"PENDING",acknowledged:true}));
      assert.equal(state.state,"unverified");
    }
    state=transition(state,event("verified_paid",{verified:true,revoked:false,purchaseState:"PURCHASED",acknowledged:true}));
    assert.equal(state.state,"verified_paid");assert.equal(state.rememberedPaid,true);
    state=transition(state,event("offline"));
    assert.equal(state.state,"paid_cached");assert.equal(state.rememberedPaid,true);
    const afterRestart=entitlement(scope,state.rememberedPaid);
    assert.equal(afterRestart.state,"paid_cached");
    state=transition(afterRestart,event("restore_started"));
    assert.equal(state.state,"paid_cached");
    state=transition(state,event("failure"));
    assert.equal(state.state,"paid_cached");
    state=transition(state,event("verified_free",{verified:true,complete:true,online:true}));
    assert.equal(state.state,"paid_cached","absence cannot evict paid cache");
    state=transition(state,event("refunded",{verified:false}));
    assert.equal(state.state,"paid_cached");
    state=transition(state,event("refunded",{verified:true}));
    assert.equal(state.state,"refunded");assert.equal(state.rememberedPaid,false);assert.equal(state.fresh,false);
    state=transition(state,event("verified_free",{verified:true,complete:false,online:true}));
    assert.equal(state.state,"unverified");
    state=transition(state,event("verified_free",{verified:true,complete:true,online:true}));
    assert.equal(state.state,"verified_free");
    state=transition(state,event("verified_paid",{verified:true,revoked:false,purchaseState:"PURCHASED",acknowledged:true}));
    state=transition(state,event("revoked",{verified:true}));
    assert.equal(state.state,"revoked");assert.equal(state.rememberedPaid,false);
    const changed={...scope,epoch:2};
    state=transition(state,{type:"account_changed",scope:changed});
    assert.equal(state.state,"unknown");assert.equal(state.scope.epoch,2);
    assert.equal(transition(state,event("verified_free",{verified:true,complete:true,online:true})),state,"old epoch rejected");
    assert.equal(transition(state,{type:"verified_paid",scope:{...changed,productId:"wrong"},verified:true}),state,"wrong SKU rejected");
    state=transition(state,{type:"verified_free",scope:changed,verified:true,complete:true,online:true});
    assert.equal(state.state,"verified_free");
    state=transition(state,{type:"foreground",scope:changed});
    assert.equal(state.state,"unknown");assert.equal(state.fresh,false);
  }
});

test("fake provider has no late banner or duplicate request after policy change",()=>{
  const d=createFakeDriver();
  const unknown={...golden.base,entitlement:{...golden.base.entitlement,state:"unknown",fresh:false}};
  assert.equal(d.update(unknown),null);
  assert.equal(d.snapshot().requests,0);
  const token=d.update(golden.base);
  assert.equal(typeof token,"number");
  assert.equal(d.update({...golden.base,bookTitle:"ignored synthetic detail"}),token);
  assert.equal(d.snapshot().requests,1);
  assert.equal(d.resolve(token,true),true);assert.equal(d.snapshot().shows,1);
  assert.equal(d.snapshot().decision.mayShowTestBanner,true);
  assert.equal(d.update(golden.base),null);assert.equal(d.snapshot().requests,1);
  d.update({...golden.base,consent:"denied"});
  assert.equal(d.snapshot().decision.mayShowTestBanner,false);
  assert.equal(d.resolve(token,true),false);
  const retry=d.update(golden.base);
  d.update({...golden.base,entitlement:{...golden.base.entitlement,state:"verified_paid",rememberedPaid:true}});
  assert.equal(d.resolve(retry,true),false);
  const third=d.update(golden.base);
  assert.equal(d.resolve(third,false),false);
  assert.equal(d.snapshot().decision.mayShowTestBanner,false);
  assert.equal(d.update(golden.base),null);
  assert.equal(d.snapshot().requests,3);
  assert.equal(d.update({...golden.base,mode:"production"}),null);
  assert.equal(d.snapshot().requests,3);
});

test("six Apple draft targets match source SKU and JPY1000, but never enable commerce",()=>{
  // Actual native candidate IDs verified against the six independent app
  // source implementations; no private ASC IDs, receipts or credentials.
  const sourceIDs={
    "sovo.apple":"io.github.somamill.listen.mobile.removeads.lifetime",
    "dict.apple":"app.dot.dict.removeads.lifetime",
    "yomiba.apple":"io.github.somamill.read.mobile.removeads.lifetime",
    "inei.apple":"com.somamill.inei.removeads.lifetime",
    "aki.apple":"com.somamill.clean.removeads.lifetime",
    "narai.apple":"com.somamill.immersed.removeads.lifetime"
  };
  assert.deepEqual(Object.keys(manifest.variants).filter(k=>manifest.variants[k].draftTarget).sort(),
    Object.keys(sourceIDs).sort());
  for(const [variant,sourceProductId] of Object.entries(sourceIDs)){
    const row=manifest.variants[variant];
    assert.equal(row.productId,sourceProductId);
    assert.deepEqual(row.draftTarget,{expectedStatus:"registered_draft",territory:"JPN",currency:"JPY",amount:1000,benefitApproved:false});
    const base={scope:{variant,store:"apple",productId:row.productId,epoch:1},sourceProductId,
      observedDraft:{productId:row.productId,bundleId:row.bundleId,purchaseType:"non_consumable",
        status:"registered_draft",territory:"JPN",currency:"JPY",amount:1000},benefitApproved:false};
    for(const approved of [false,true,undefined]){
      assert.deepEqual(checkAppleDraft({...base,benefitApproved:approved}),
        {matchesDraft:true,mayEnableCommerce:false,reason:"benefit_not_approved"});
    }
    for(const v of golden.appleDraftVectors){
      const input={...base,...v.patch,
        scope:{...base.scope,...v.scopePatch},observedDraft:{...base.observedDraft,...v.proofPatch}};
      assert.deepEqual(checkAppleDraft(input),v.expect,variant+" "+v.name);
    }
  }
  for(const variant of Object.keys(manifest.variants).filter(k=>!sourceIDs[k])){
    const row=manifest.variants[variant];
    const r=checkAppleDraft({scope:{variant,store:row.store,productId:row.productId,epoch:1}});
    assert.equal(r.matchesDraft,false);assert.equal(r.mayEnableCommerce,false);
  }
  for(const invalid of [null,undefined,{},false,"test"]){
    assert.equal(checkAppleDraft(invalid).mayEnableCommerce,false);
  }
});
