import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const localRequire = createRequire(import.meta.url);
const requireTool = process.env.GSTACK_NODE_MODULES
  ? createRequire(path.join(process.env.GSTACK_NODE_MODULES, '..', 'package.json'))
  : localRequire;
const { Workbook, SpreadsheetFile } = await import(
  pathToFileURL(requireTool.resolve('@oai/artifact-tool')).href
);
const assumptionsPath = process.env.GSTACK_ASSUMPTIONS_PATH ??
  path.join(root, 'assets', 'ai-application-example', 'assumptions.json');
const input = JSON.parse(await fs.readFile(assumptionsPath, 'utf8'));
const outputPath = process.argv[2] ?? path.join(root, 'examples', 'ai-company-model.xlsx');
const wb = Workbook.create();
const sheetNames = ['Overview', 'Income Statement', 'Balance Sheet', 'Cash Flow', 'Revenue',
  'AI Serving', 'People and Opex', 'Working Capital', 'Assets and Funding', 'Inputs', 'Checks'];
const tabs = Object.fromEntries(sheetNames.map(name => [name, wb.worksheets.add(name)]));
const map = {};
const colors = { ink: '#162E46', accent: '#DCEBF5', edit: '#EDF4FC', muted: '#526B81' };
const money = '#,##0.0;(#,##0.0);"-"';
const integers = '#,##0;(#,##0);"-"';
const percent = '0.0%;(0.0%);"-"';
const column = index => {
  let result = '';
  for (let n = index + 1; n; n = Math.floor((n - 1) / 26)) {
    result = String.fromCharCode(65 + (n - 1) % 26) + result;
  }
  return result;
};
const last = column(input.months);
const driverRows = Object.keys(input.drivers);
const openingRows = Object.keys(input.opening);
const at = (sheet, col, key) => `'${sheet}'!${col}${map[sheet][key]}`;
const lookup = key => `'Inputs'!$E$${6 + driverRows.indexOf(key)}`;
const opening = key => `'Inputs'!$E$${8 + driverRows.length + openingRows.indexOf(key)}`;
const commissioning = `MAX(${lookup('readyMonth')},${lookup('capexMonth')})`;
const pretty = text => text.replace(/[A-Z]/g, match => ' ' + match.toLowerCase()).replace(/^./, c => c.toUpperCase());
const period = (sheet, key, c) => at(sheet, c, key);

function banner(range, dark = false) {
  range.format.fill = dark ? colors.ink : colors.accent;
  range.format.font = { bold: true, color: dark ? '#FFFFFF' : colors.ink, size: dark ? 14 : 10 };
  range.format.rowHeight = dark ? 27 : 20;
}
for (const [name, tab] of Object.entries(tabs)) {
  tab.showGridLines = false;
  tab.getRange('A:A').format.columnWidth = 39;
  tab.getRange('B:' + last).format.columnWidth = 13;
  tab.getRange('A1').values = [[name === 'Overview' ? 'Relay AI | Strategic Finance' : name]];
  banner(tab.getRange('A1:' + (name === 'Inputs' ? 'E' : last) + '1'), true);
  if (!['Overview', 'Inputs'].includes(name)) {
    tab.getRange('A3').values = [['USD thousands unless stated']];
    tab.getRange('B3:' + last + '3').values = [Array.from({ length: input.months }, (_, i) => i + 1)];
    tab.getRange('A4').values = [['Forecast month']];
    tab.getRange('B4:' + last + '4').formulas = [Array.from({ length: input.months }, (_, i) =>
      [`=DATE(2027,${i + 1},1)`][0])];
    tab.getRange('B4:' + last + '4').setNumberFormat('mmm-yy');
    banner(tab.getRange('A4:' + last + '4'));
  }
}

const controls = tabs.Inputs;
controls.getRange('A3:E3').values = [['Driver / opening balance', ...input.scenarioNames, 'Active']];
controls.getRange('B:E').format.columnWidth = 22;
banner(controls.getRange('A3:E3'));
controls.getRange('A5').values = [['Operating drivers and financial terms']];
banner(controls.getRange('A5:E5'));
controls.getRange('A6:D' + (5 + driverRows.length)).values = driverRows.map(key => [pretty(key), ...input.drivers[key]]);
controls.getRange('B6:D' + (5 + driverRows.length)).format.fill = colors.edit;
controls.getRange('E6:E' + (5 + driverRows.length)).formulas = driverRows.map((_, i) =>
  [`=INDEX(B${6 + i}:D${6 + i},1,Overview!$B$3)`]);
const rates = ['attach','renewal','accepted','billable','fallback','cacheShare','humanShare','sbcRate',
  'newCommissionPct','renewCommissionPct','leaseRate','debtMonthlyRate','requestedOwnedShare'];
for (const key of rates) {
  const row = 6 + driverRows.indexOf(key);
  controls.getRange('B' + row + ':E' + row).setNumberFormat(percent);
}
const openRow = 8 + driverRows.length;
controls.getRange('A' + (openRow - 1)).values = [['Opening trial balance inputs']];
banner(controls.getRange('A' + (openRow - 1) + ':E' + (openRow - 1)));
openingRows.forEach((key, index) => {
  controls.getRange('A' + (openRow + index)).values = [[pretty(key)]];
  controls.getRange('E' + (openRow + index)).values = [[input.opening[key]]];
});
controls.getRange('E' + openRow + ':E' + (openRow + openingRows.length - 1)).format.fill = colors.edit;

const builds = {};
function define(sheet, lines) {
  builds[sheet] = lines;
  map[sheet] = Object.fromEntries(lines.map(([key], index) => [key, index + 6]));
}
define('Revenue', [
  ['eligible','Eligible opportunities', x => x.d('eligible')],
  ['bookings','New attached bookings', x => x.s('eligible')+'*'+x.d('attach')],
  ['beginBacklog','Opening deployment backlog', x => x.start('0','endBacklog')],
  ['slots','Deployment slots available', x => x.d('deploymentSlots')+`+IF(${x.m}>=${x.d('slotRampMonth')},${x.d('addedSlots')},0)`],
  ['newLive','New live deployments', x => `MIN(${x.s('beginBacklog')}+${x.s('bookings')},${x.s('slots')})`],
  ['endBacklog','Ending deployment backlog', x => x.s('beginBacklog')+'+'+x.s('bookings')+'-'+x.s('newLive')],
  ['beginLive','Opening live customers', x => x.start(x.o('customers'),'endLive')],
  ['expiring','Contracts at renewal', x => x.i < 12 ? x.o('customers')+'/12'
    : x.ref('Revenue','newLive',column(x.i-11))+'+'+x.ref('Revenue','renewed',column(x.i-11))],
  ['renewed','Renewed contracts', x => x.s('expiring')+'*'+x.d('renewal')],
  ['churned','Churn at contract expiry', x => x.s('expiring')+'-'+x.s('renewed')],
  ['endLive','Closing live customers', x => x.s('beginLive')+'-'+x.s('churned')+'+'+x.s('newLive'), 'total'],
  ['submitted','Submitted workloads (000s)', x => x.s('endLive')+'*'+x.d('usagePerLive')],
  ['accepted','Accepted workloads (000s)', x => x.s('submitted')+'*'+x.d('accepted')],
  ['billable','Billable workloads (000s)', x => x.s('accepted')+'*'+x.d('billable')],
  ['platform','Platform revenue', x => x.s('endLive')+'*'+x.d('platformMonthly')],
  ['usage','Usage revenue', x => x.s('billable')+'*'+x.d('usageRate')],
  ['total','Total recognized revenue', x => x.s('platform')+'+'+x.s('usage'), 'total'],
  ['newBill','New annual platform invoices', x => x.s('newLive')+'*'+x.d('platformMonthly')+'*12'],
  ['renewBill','Renewal platform invoices', x => x.s('renewed')+'*'+x.d('platformMonthly')+'*12'],
  ['invoices','Total invoices incl. usage', x => x.s('newBill')+'+'+x.s('renewBill')+'+'+x.s('usage'), 'total']
]);
define('AI Serving', [
  ['attempted','Serving attempts incl. fallbacks (000s)', x => x.ref('Revenue','submitted')+`*(1+${x.d('fallback')})`],
  ['desired','Attempts requested on owned compute', x => x.s('attempted')+'*'+x.d('requestedOwnedShare')],
  ['capacity','Owned compute usable capacity (000s)', x => `IF(AND(${x.m}>=${commissioning},${x.d('ownedCapex')}>0),${x.d('usableOwnedTaskCapacity')},0)`],
  ['own','Owned serving attempts (000s)', x => `MIN(${x.s('desired')},${x.s('capacity')})`],
  ['cloud','API serving attempts incl. overflow', x => x.s('attempted')+'-'+x.s('own')],
  ['uncached','Uncached input tokens (millions)', x => x.s('cloud')+'*'+x.d('inputK')+`*(1-${x.d('cacheShare')})`],
  ['cached','Cached input tokens (millions)', x => x.s('cloud')+'*'+x.d('inputK')+'*'+x.d('cacheShare')],
  ['output','Output tokens (millions)', x => x.s('cloud')+'*'+x.d('outputK')],
  ['api','API token expense', x => `(${x.s('uncached')}*${x.d('inputRate')}+${x.s('cached')}*${x.d('cachedRate')}+${x.s('output')}*${x.d('outputRate')})/1000`],
  ['tool','Tool and retrieval expense', x => x.s('attempted')+'*'+x.d('toolRate')],
  ['human','Human escalations and review', x => x.ref('Revenue','submitted')+'*'+x.d('humanShare')+'*'+x.d('minutes')+'/60*'+x.d('reviewHourly')],
  ['ownOpex','Owned power and fixed operations', x => x.s('own')+'*'+x.d('ownedPowerPerTask')+`+IF(${x.s('capacity')}>0,${x.d('ownedFixedOpex')},0)`],
  ['startPrepay','Opening API credits', x => x.start(x.o('gpuPrepaid'),'endPrepay')],
  ['buyCredits','API credits prepaid in cash', x => `IF(AND(${x.m}>=${x.d('firstCloudMonth')},MOD(${x.m}-${x.d('firstCloudMonth')},3)=0),${x.d('cloudQuarterTopup')},0)`],
  ['usedCredits','Credits applied to API use', x => `MIN(${x.s('startPrepay')}+${x.s('buyCredits')},${x.s('api')})`],
  ['expiry','Credits expired and expensed', x => `IF(AND(${x.m}>=${x.d('firstCloudMonth')},MOD(${x.m}-${x.d('firstCloudMonth')},3)=2),${x.s('startPrepay')}+${x.s('buyCredits')}-${x.s('usedCredits')},0)`],
  ['endPrepay','Unused prepaid cloud credits', x => x.s('startPrepay')+'+'+x.s('buyCredits')+'-'+x.s('usedCredits')+'-'+x.s('expiry'),'total'],
  ['overage','API usage invoiced after credits', x => x.s('api')+'-'+x.s('usedCredits')],
  ['serving','Serving expense excl. people/depreciation', x => ['api','tool','human','ownOpex','expiry'].map(x.s).join('+'),'total'],
  ['costAccepted','Serving expense per accepted task ($)', x => `IF(${x.ref('Revenue','accepted')}>0,${x.s('serving')}/${x.ref('Revenue','accepted')},0)`]
]);
define('People and Opex', [
  ...[['support','Support and delivery'],['rd','Research and development'],
    ['sm','Sales and marketing'],['ga','General and administrative']].flatMap(([key,label])=>[
    [key+'HC',label+' FTE',x=> x.d(key+'Fte')+`+INT((${x.m}-1)/MAX(1,${x.d(key+'HireEvery')}))`],
    [key+'Pay',label+' cash compensation',x=>x.s(key+'HC')+'*'+x.d(key+'Cost')],
    [key+'Sbc',label+' stock compensation',x=>x.s(key+'Pay')+'*'+x.d('sbcRate')]
  ]),
  ['allSbc','Total stock compensation',x=>['support','rd','sm','ga'].map(key=>x.s(key+'Sbc')).join('+'),'total'],
  ['rdCompute','Training and evaluation compute',x=>x.d('rdCompute')],
  ['rdOther','Other R&D',x=>x.d('rdOther')],
  ['smOther','Other S&M',x=>x.d('smOther')],
  ['gaOther','Other G&A',x=>x.d('gaOther')],
  ['newCommission','Incremental contract commissions paid',x=>x.ref('Revenue','newBill')+'*'+x.d('newCommissionPct')+'+'+x.ref('Revenue','renewBill')+'*'+x.d('renewCommissionPct')],
  ['commissionAmort','Deferred commission amortization',x=>
    `IF(${x.m}<=${x.d('existingCommissionMonths')},${x.o('commissions')}/MAX(1,${x.d('existingCommissionMonths')}),0)`+
    `+SUM(INDEX($B${map['People and Opex'].newCommission}:${x.c}${map['People and Opex'].newCommission},1,MAX(1,${x.m}-${x.d('commissionMonths')}+1)):${x.s('newCommission')})/MAX(1,${x.d('commissionMonths')})`]
]);
define('Working Capital', [
  ['beginAR','Opening accounts receivable', x=>x.start(x.o('ar'),'endAR')],
  ['invoices','Invoiced to customers', x=>x.ref('Revenue','invoices')],
  ['collections','Cash collections (net 30)',x=>x.s('beginAR')],
  ['endAR','Closing accounts receivable',x=>x.s('beginAR')+'+'+x.s('invoices')+'-'+x.s('collections'),'total'],
  ['beginDef','Opening deferred revenue',x=>x.start(x.o('deferred'),'endDef')],
  ['platformBilled','Annual platform invoices',x=>x.ref('Revenue','newBill')+'+'+x.ref('Revenue','renewBill')],
  ['recognized','Platform revenue recognized',x=>x.ref('Revenue','platform')],
  ['endDef','Closing deferred revenue',x=>x.s('beginDef')+'+'+x.s('platformBilled')+'-'+x.s('recognized'),'total'],
  ['apStart','Opening vendor payable',x=>x.start(x.o('ap'),'apEnd')],
  ['cloudBills','Invoiced serving charges',x=>['overage','tool','ownOpex'].map(key=>x.ref('AI Serving',key)).join('+')],
  ['rdBills','Invoiced R&D cloud',x=>x.ref('People and Opex','rdCompute')],
  ['vendorPaid','Cash vendor payments (net 30)',x=>x.s('apStart')],
  ['apEnd','Closing vendor payable',x=>x.s('apStart')+'+'+x.s('cloudBills')+'+'+x.s('rdBills')+'-'+x.s('vendorPaid'),'total'],
  ['startComm','Opening deferred commissions',x=>x.start(x.o('commissions'),'endComm')],
  ['addedComm','Capitalized incremental commissions',x=>x.ref('People and Opex','newCommission')],
  ['amortComm','Commission amortization',x=>x.ref('People and Opex','commissionAmort')],
  ['endComm','Closing deferred commissions',x=>x.s('startComm')+'+'+x.s('addedComm')+'-'+x.s('amortComm'),'total']
]);
define('Assets and Funding', [
  ['openingPPE','Opening net PP&E excluding CIP',x=>x.start(x.o('ppe'),'endPPE')],
  ['openingCIP','Opening construction in progress',x=>x.start('0','endCIP')],
  ['equipment','Owned compute capex cash',x=>`IF(${x.m}=${x.d('capexMonth')},${x.d('ownedCapex')},0)`],
  ['maintenance','Other capex cash',x=>x.d('maintenanceCapex')],
  ['commissioned','Placed in service from CIP',x=>`IF(${x.m}=${commissioning},${x.s('openingCIP')}+${x.s('equipment')},0)`],
  ['endCIP','Closing construction in progress',x=>x.s('openingCIP')+'+'+x.s('equipment')+'-'+x.s('commissioned')],
  ['servingDA','Serving depreciation',x=>
    `IF(AND(${x.m}>=${commissioning},${x.m}<${commissioning}+${x.d('ownedLife')}),${x.d('ownedCapex')}/MAX(1,${x.d('ownedLife')}),0)`],
  ['otherDA','Other depreciation',x=>
    `IF(${x.m}<=${x.d('openingPpeLife')},${x.o('ppe')}/MAX(1,${x.d('openingPpeLife')}),0)`+
    `+MIN(${x.m},${x.d('maintenanceLife')})*${x.d('maintenanceCapex')}/MAX(1,${x.d('maintenanceLife')})`],
  ['endPPE','Closing net deployed PP&E',x=>x.s('openingPPE')+'+'+x.s('maintenance')+'+'+x.s('commissioned')+'-'+x.s('servingDA')+'-'+x.s('otherDA'),'total'],
  ['opexLeaseBegin','Opening operating lease liability',x=>x.start(x.o('lease'),'leaseEnd')],
  ['leaseInterest','Lease liability accretion',x=>x.s('opexLeaseBegin')+'*'+x.d('leaseRate')],
  ['rent','Operating lease cash and single expense',x=>`MIN(${x.d('leaseCashRent')},${x.s('opexLeaseBegin')}+${x.s('leaseInterest')})`],
  ['leaseEnd','Ending operating lease liability',x=>x.s('opexLeaseBegin')+'+'+x.s('leaseInterest')+'-'+x.s('rent')],
  ['rou','Closing operating lease ROU asset',x=>x.start(x.o('rou'),'rou')+'-'+x.s('rent')+'+'+x.s('leaseInterest')],
  ['debtBegin','Opening debt principal',x=>x.start(x.o('debt'),'debtEnd')],
  ['debtRaised','New drawn debt',x=>`IF(${x.m}=${x.d('debtDrawMonth')},${x.d('debtDraw')},0)`],
  ['interest','Cash interest',x=>`(${x.s('debtBegin')}+${x.s('debtRaised')})*${x.d('debtMonthlyRate')}`],
  ['principal','Debt principal paid',x=>`MIN(${x.s('debtBegin')}+${x.s('debtRaised')},${x.d('debtPrincipal')})`],
  ['debtEnd','Closing debt',x=>x.s('debtBegin')+'+'+x.s('debtRaised')+'-'+x.s('principal'),'total'],
  ['debtCurrent','Current portion, modeled next 12 months',x=>`MIN(${x.s('debtEnd')},12*${x.d('debtPrincipal')})`],
  ['funding','Assumed equity proceeds',x=>`IF(${x.m}=${x.d('equityRaiseMonth')},${x.d('equityRaise')},0)`]
]);
define('Income Statement', [
  ['platform','Platform subscriptions',x=>x.ref('Revenue','platform')],
  ['usage','Metered usage and overage',x=>x.ref('Revenue','usage')],
  ['totalRevenue','Total revenue',x=>x.s('platform')+'+'+x.s('usage'),'total'],
  ['api','API tokens and expired credits',x=>x.ref('AI Serving','api')+'+'+x.ref('AI Serving','expiry')],
  ['tool','Tool calls and retrieval',x=>x.ref('AI Serving','tool')],
  ['human','Human exceptions and escalation',x=>x.ref('AI Serving','human')],
  ['ownedOpex','Owned compute run costs',x=>x.ref('AI Serving','ownOpex')],
  ['support','Support cash payroll and SBC',x=>x.ref('People and Opex','supportPay')+'+'+x.ref('People and Opex','supportSbc')],
  ['servingDA','Serving depreciation',x=>x.ref('Assets and Funding','servingDA')],
  ['cogs','Total cost of revenue',x=>['api','tool','human','ownedOpex','support','servingDA'].map(x.s).join('+'),'total'],
  ['gross','Gross profit',x=>x.s('totalRevenue')+'-'+x.s('cogs'),'total'],
  ['margin','Gross margin',x=>`IF(${x.s('totalRevenue')}>0,${x.s('gross')}/${x.s('totalRevenue')},0)`, 'pct'],
  ['rd','Research and development',x=>['rdPay','rdSbc','rdCompute','rdOther'].map(key=>x.ref('People and Opex',key)).join('+')],
  ['sm','Sales and marketing',x=>['smPay','smSbc','smOther','commissionAmort'].map(key=>x.ref('People and Opex',key)).join('+')],
  ['ga','General and administrative',x=>['gaPay','gaSbc','gaOther'].map(key=>x.ref('People and Opex',key)).join('+')+'+'+x.ref('Assets and Funding','rent')+'+'+x.ref('Assets and Funding','otherDA')],
  ['operating','Operating profit / (loss)',x=>x.s('gross')+'-'+x.s('rd')+'-'+x.s('sm')+'-'+x.s('ga'),'total'],
  ['interest','Interest expense',x=>x.ref('Assets and Funding','interest')],
  ['tax','Income tax, synthetic cash provision',x=>x.d('cashTax')],
  ['net','Net income / (loss)',x=>x.s('operating')+'-'+x.s('interest')+'-'+x.s('tax'),'total']
]);
define('Cash Flow', [
  ['openingCash','Opening cash',x=>x.start(x.o('cash'),'closingCash')],
  ['net','Net income / (loss)',x=>x.ref('Income Statement','net')],
  ['da','Depreciation add-back',x=>x.ref('Assets and Funding','servingDA')+'+'+x.ref('Assets and Funding','otherDA')],
  ['sbc','Stock compensation add-back',x=>x.ref('People and Opex','allSbc')],
  ['ar','Change in accounts receivable',x=>x.ref('Working Capital','beginAR')+'-'+x.ref('Working Capital','endAR')],
  ['def','Change in deferred revenue',x=>x.ref('Working Capital','endDef')+'-'+x.ref('Working Capital','beginDef')],
  ['prepay','Change in prepaid compute',x=>x.ref('AI Serving','startPrepay')+'-'+x.ref('AI Serving','endPrepay')],
  ['comm','Change in deferred commissions',x=>x.ref('Working Capital','startComm')+'-'+x.ref('Working Capital','endComm')],
  ['ap','Change in vendor payables',x=>x.ref('Working Capital','apEnd')+'-'+x.ref('Working Capital','apStart')],
  ['cfo','Cash flow from operations',x=>['net','da','sbc','ar','def','prepay','comm','ap'].map(x.s).join('+'),'total'],
  ['capex','Compute and maintenance capex',x=>'-'+x.ref('Assets and Funding','equipment')+'-'+x.ref('Assets and Funding','maintenance')],
  ['fcf','Cash flow after capex',x=>x.s('cfo')+'+'+x.s('capex'),'total'],
  ['debt','Net debt proceeds',x=>x.ref('Assets and Funding','debtRaised')+'-'+x.ref('Assets and Funding','principal')],
  ['equity','Equity proceeds assumption',x=>x.ref('Assets and Funding','funding')],
  ['cff','Cash flow from financing',x=>x.s('debt')+'+'+x.s('equity'),'total'],
  ['cashChange','Net change in cash',x=>x.s('fcf')+'+'+x.s('cff')],
  ['closingCash','Closing cash',x=>x.s('openingCash')+'+'+x.s('cashChange'),'total'],
  ['cashWithoutEquity','Closing cash before assumed equity',x=>x.s('closingCash')+
    `-SUM($B${map['Cash Flow'].equity}:${x.c}${map['Cash Flow'].equity})`],
  ['floor','Cash floor',x=>x.d('cashFloor')],
  ['floorGap','Cash shortfall to floor',x=>`MAX(0,${x.s('floor')}-${x.s('closingCash')})`]
]);
define('Balance Sheet', [
  ['cash','Cash and equivalents',x=>x.ref('Cash Flow','closingCash')],
  ['ar','Accounts receivable',x=>x.ref('Working Capital','endAR')],
  ['prepay','Prepaid cloud and API credits',x=>x.ref('AI Serving','endPrepay')],
  ['comm','Deferred contract acquisition costs',x=>x.ref('Working Capital','endComm')],
  ['ppe','Net PP&E in service',x=>x.ref('Assets and Funding','endPPE')],
  ['cip','Construction in progress',x=>x.ref('Assets and Funding','endCIP')],
  ['rou','Operating lease right-of-use assets',x=>x.ref('Assets and Funding','rou')],
  ['assets','Total assets',x=>['cash','ar','prepay','comm','ppe','cip','rou'].map(x.s).join('+'),'total'],
  ['ap','Accounts payable',x=>x.ref('Working Capital','apEnd')],
  ['deferred','Deferred platform revenue',x=>x.ref('Working Capital','endDef')],
  ['lease','Operating lease liabilities',x=>x.ref('Assets and Funding','leaseEnd')],
  ['currentDebt','Current debt',x=>x.ref('Assets and Funding','debtCurrent')],
  ['longDebt','Long-term debt',x=>x.ref('Assets and Funding','debtEnd')+'-'+x.s('currentDebt')],
  ['liabilities','Total liabilities',x=>['ap','deferred','lease','currentDebt','longDebt'].map(x.s).join('+'),'total'],
  ['apic','Paid-in capital incl. stock compensation',x=>x.start(x.o('paidInCapital'),'apic')+
    '+'+x.ref('Assets and Funding','funding')+'+'+x.ref('People and Opex','allSbc')],
  ['earnings','Retained earnings / (deficit)',x=>x.start(x.o('retainedEarnings'),'earnings')+
    '+'+x.ref('Income Statement','net')],
  ['equity','Closing stockholders equity',x=>x.s('apic')+'+'+x.s('earnings'),'total'],
  ['totalLE','Total liabilities and equity',x=>x.s('equity')+'+'+x.s('liabilities'),'total']
]);
define('Checks', [
  ['balance','Balance sheet equation',x=>x.ref('Balance Sheet','assets')+'-'+x.ref('Balance Sheet','totalLE')],
  ['cashDirect','Direct cash receipts less payments',x=>x.ref('Working Capital','collections')+'-('+
    ['vendorPaid'].map(key=>x.ref('Working Capital',key)).join('+')+'+'+
    ['buyCredits','human'].map(key=>x.ref('AI Serving',key)).join('+')+'+'+
    ['supportPay','rdPay','smPay','gaPay','rdOther','smOther','gaOther','newCommission'].map(key=>x.ref('People and Opex',key)).join('+')+'+'+
    ['rent','interest'].map(key=>x.ref('Assets and Funding',key)).join('+')+'+'+x.ref('Income Statement','tax')+')'],
  ['cashProof','Direct less indirect operating cash flow',x=>x.s('cashDirect')+'-'+x.ref('Cash Flow','cfo')],
  ['tasks','Cloud and owned attempts reconciliation',x=>x.ref('AI Serving','cloud')+'+'+x.ref('AI Serving','own')+'-'+x.ref('AI Serving','attempted')],
  ['backlog','Working backlog recovery check',x=>x.ref('Revenue','beginBacklog')+'+'+x.ref('Revenue','bookings')+'-'+x.ref('Revenue','newLive')+'-'+x.ref('Revenue','endBacklog')],
  ['signed','Balance and schedule exceptions',x=>
    `IF(AND(ABS(${x.s('balance')})<0.00001,ABS(${x.s('cashProof')})<0.00001,ABS(${x.s('tasks')})<0.00001,ABS(${x.s('backlog')})<0.00001,MIN(${x.ref('Revenue','endLive')},${x.ref('Working Capital','endDef')},${x.ref('AI Serving','endPrepay')},${x.ref('Working Capital','endComm')},${x.ref('Assets and Funding','endPPE')})>=-0.00001),0,1)`,'total']
]);

for (const [name, lines] of Object.entries(builds)) {
  const sheet = tabs[name];
  for (const [key,label,formula,style] of lines) {
    const row = map[name][key];
    sheet.getRange('A'+row).values = [[label]];
    const result = Array.from({ length: input.months }, (_, i) => {
      const c = column(i+1), prior = column(i);
      const ref = (sheet, metric, col = c) => period(sheet,metric,col);
      return '=' + formula({
        i,c,m:c+'$3',d:lookup,o:opening,ref,
        s:k=>at(name,c,k),
        start:(initial,k)=>i===0?initial:at(name,prior,k)
      });
    });
    const range = sheet.getRange('B'+row+':'+last+row);
    range.formulas = [result];
    range.setNumberFormat(style==='pct'?percent:money);
    if (style==='total') banner(sheet.getRange('A'+row+':'+last+row));
  }
}

const review = tabs.Overview;
review.getRange('A:A').format.columnWidth = 42;
review.getRange('B:B').format.columnWidth = 27;
review.getRange('C:D').format.columnWidth = 19;
review.getRange('A3:A4').values = [['Scenario index (1 to 3)'],['Selected view']];
review.getRange('B3').values = [[1]];
review.getRange('B3').format.fill = colors.edit;
review.getRange('B4').formulas = [['=INDEX(Inputs!B3:D3,1,B3)']];
review.getRange('A6:D6').values = [['Financial results | USD thousands','Year 1','Year 2','24 months']];
banner(review.getRange('A6:D6'));
const span = (sheet,key,a,b) => `'${sheet}'!${a}${map[sheet][key]}:${b}${map[sheet][key]}`;
function reviewRow(row, label, build, format=money) {
  review.getRange('A'+row).values = [[label]];
  const values = [['B','M'],['N',last],['B',last]].map(([a,b])=>'='+build(a,b));
  review.getRange('B'+row+':D'+row).formulas = [values];
  review.getRange('B'+row+':D'+row).setNumberFormat(format);
}
const sum = (sheet,key) => (a,b)=>`SUM(${span(sheet,key,a,b)})`;
const end = (sheet,key) => (_,b)=>at(sheet,b,key);
reviewRow(7,'Revenue',sum('Income Statement','totalRevenue'));
reviewRow(8,'Gross margin',(a,b)=>`IFERROR(SUM(${span('Income Statement','gross',a,b)})/SUM(${span('Income Statement','totalRevenue',a,b)}),0)`,percent);
reviewRow(9,'Operating profit / (loss)',sum('Income Statement','operating'));
reviewRow(10,'Cash flow from operations',sum('Cash Flow','cfo'));
reviewRow(11,'Cash flow after capex',sum('Cash Flow','fcf'));
reviewRow(12,'Closing cash',end('Cash Flow','closingCash'));
reviewRow(13,'Lowest modeled cash',(a,b)=>`MIN(${span('Cash Flow','closingCash',a,b)},${at('Cash Flow',a,'openingCash')})`);
reviewRow(14,'Funding gap to cash floor',(a,b)=>`MAX(0,${lookup('cashFloor')}-MIN(${span('Cash Flow','closingCash',a,b)},${at('Cash Flow',a,'openingCash')}))`);
reviewRow(15,'Closing deployment backlog',end('Revenue','endBacklog'));
reviewRow(16,'Balance and schedule exceptions',sum('Checks','signed'),integers);
const unfinancedLow = (a,b) =>
  `MIN(${span('Cash Flow','cashWithoutEquity',a,b)},${a==='B'?opening('cash'):at('Cash Flow','M','cashWithoutEquity')})`;
reviewRow(17,'Lowest cash without assumed equity',unfinancedLow);
reviewRow(18,'Funding gap without assumed equity',(a,b)=>`MAX(0,${lookup('cashFloor')}-${unfinancedLow(a,b)})`);
review.getRange('A20:D20').values = [['Model boundary and scenario controls',null,null,null]];
banner(review.getRange('A20:D20'));
for (const [i,line] of [
  'Synthetic enterprise AI application. Three scenarios share one formula build.',
  'Scenario 3 changes only owned compute and associated financing. Overflow stays on the API.',
  'Cash before equity strips out projected equity proceeds and retains the modeled debt.',
  'Billing and vendor lag are one month. Cash breakpoints use month-end balances.',
  'Open Checks for the balance sheet and independent direct cash-flow proof.'
].entries()) {
  review.getRange('A'+(21+i)).values = [[line]];
}

const summary = [];
for (let scenario = 1; scenario <= input.scenarioNames.length; scenario++) {
  review.getRange('B3').values = [[scenario]];
  wb.recalculate();
  const displayed = review.getRange('D7:D18').values.flat();
  if (displayed.some(value => typeof value !== 'number' || !Number.isFinite(value))) {
    throw Error(`Invalid outputs: ${scenario} ${JSON.stringify(displayed)}`);
  }
  if (displayed[9] !== 0) throw Error(`Reconciliation failed: ${scenario}`);
  summary.push({scenario:input.scenarioNames[scenario-1], revenue:displayed[0],
    grossMargin:displayed[1], operatingIncome:displayed[2], operatingCashFlow:displayed[3],
    cashAfterCapex:displayed[4], endingCash:displayed[5], minimumCash:displayed[6],
    fundingGap:displayed[7], backlog:displayed[8], exceptions:displayed[9],
    cashWithoutEquity:displayed[10], gapWithoutEquity:displayed[11]});
  if (process.env.GSTACK_EXPORT_SCENARIOS) {
    const test = await SpreadsheetFile.exportXlsx(wb);
    await test.save(path.join(process.env.GSTACK_EXPORT_SCENARIOS,'scenario-'+scenario+'.xlsx'));
  }
}
review.getRange('B3').values = [[1]];
wb.recalculate();
const file = await SpreadsheetFile.exportXlsx(wb);
await file.save(outputPath);
if (process.env.GSTACK_RENDER_DIR) {
  for (const [sheetName, range] of [['Overview','A1:D25'],['Balance Sheet','A1:H24']]) {
    const preview = await wb.render({sheetName,range,format:'png'});
    await fs.writeFile(path.join(process.env.GSTACK_RENDER_DIR,sheetName+'.png'),
      new Uint8Array(await preview.arrayBuffer()));
  }
}
console.log(JSON.stringify(summary,null,2));
