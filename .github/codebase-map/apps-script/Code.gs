/**
 * 코드베이스 맵 측정 데이터 저장소 (Google Apps Script + Google Sheets)
 *
 * 시트 (없으면 자동 생성)
 *   view       : HTML 열람 기록                 (브라우저, 토큰 없음)
 *   vote       : 도움됨/도움 안 됨/분석 오류 투표 (브라우저, 토큰 없음, 1인 1이슈 1표)
 *   manifest   : HTML이 가리킨 파일 목록        (HTML 생성 파이프라인)
 *   result     : 해결된 이슈별 측정 결과        (GitHub Actions, PR 머지 시)
 *
 * 설정: 프로젝트 설정 > 스크립트 속성
 *   WRITE_TOKEN : GitHub 시크릿 CODEBASE_MAP_TOKEN과 같은 값
 *   SHEET_ID    : (독립 실행형 스크립트일 때만) 데이터를 쌓을 구글 시트 ID. 시트에서 확장 프로그램으로 만든 스크립트라면 비워둔다
 * 배포: 배포 > 새 배포 > 웹 앱 / 실행: 나 / 액세스: 모든 사용자
 * 코드를 고친 뒤에는 배포 > 배포 관리 > 수정 > 새 버전 으로 다시 배포해야 반영된다.
 */

const HEADERS = {
  view: ['received_at', 'issue', 'viewer', 'page'],
  vote: ['received_at', 'issue', 'viewer', 'vote', 'reason'],
  manifest: ['received_at', 'issue', 'generated_at', 'files'],
  result: [
    'received_at', 'issue', 'pr_number', 'pr_url', 'author', 'merged_at',
    'html_viewed', 'first_viewed_at', 'author_vote',
    'has_manifest', 'file_precision', 'file_recall', 'file_f1',
    'module_precision', 'module_recall', 'module_f1', 'top3_hit',
    'missed_files', 'extra_files', 'notes',
  ],
};

// 브라우저에서 오는 기록만 토큰 없이 허용 (HTML 안에 토큰을 넣을 수 없으므로)
const PUBLIC_TYPES = ['view', 'vote'];
const VOTES = ['helpful', 'not_helpful', 'wrong'];
const ISSUE_RE = /^[A-Z][A-Z0-9]+-\d+$/;

function doPost(e) {
  let body;
  try {
    body = JSON.parse(e.postData.contents);
  } catch (err) {
    return json_({ ok: false, error: 'invalid_json' });
  }
  const type = body.type;
  const known = !!HEADERS[type];
  if (!known) return json_({ ok: false, error: 'unknown_type' });
  if (PUBLIC_TYPES.indexOf(type) === -1 && !authorized_(body.token)) {
    return json_({ ok: false, error: 'unauthorized' });
  }
  if (!ISSUE_RE.test(String(body.issue || ''))) {
    return json_({ ok: false, error: 'invalid_issue_key' });
  }
  // 시각은 브라우저/러너 시계가 아니라 서버 수신 시각 사용 (시계 오차 방지)
  body.received_at = new Date().toISOString();

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    if (type === 'vote') return json_(vote_(body));
    if (type === 'manifest' && typeof body.files !== 'string') {
      body.files = JSON.stringify(body.files || []);
    }
    append_(type, body);
    return json_({ ok: true });
  } finally {
    lock.releaseLock();
  }
}

/** 투표: 한 사용자는 한 HTML(이슈)에 한 번만 */
function vote_(body) {
  const viewer = String(body.viewer || '').trim().toLowerCase();
  if (!viewer || viewer === 'unknown') return { ok: false, error: 'viewer_required' };
  if (VOTES.indexOf(body.vote) === -1) return { ok: false, error: 'invalid_vote' };

  const values = sheet_('vote').getDataRange().getValues();
  for (let i = 1; i < values.length; i++) {
    if (values[i][1] === body.issue && String(values[i][2]).toLowerCase() === viewer) {
      return { ok: false, error: 'already_voted', vote: values[i][3] };
    }
  }
  append_('vote', {
    received_at: body.received_at,
    issue: body.issue,
    viewer: viewer,
    vote: body.vote,
    reason: String(body.reason || '').slice(0, 300),
  });
  return { ok: true, vote: body.vote };
}

function doGet(e) {
  const p = e.parameter || {};
  if (!authorized_(p.token)) return json_({ ok: false, error: 'unauthorized' });
  if (!HEADERS[p.sheet]) return json_({ ok: false, error: 'unknown_sheet' });

  const values = sheet_(p.sheet).getDataRange().getValues();
  const headers = values.shift();
  let rows = values.map(function (r) {
    const o = {};
    headers.forEach(function (h, i) {
      o[h] = r[i] instanceof Date ? r[i].toISOString() : r[i];
    });
    o.viewed_at = o.received_at; // view 시트용 별칭
    return o;
  });
  ['issue'].forEach(function (k) {
    if (p[k]) rows = rows.filter(function (r) { return String(r[k]) === p[k]; });
  });
  return json_({ ok: true, rows: rows });
}

function append_(type, body) {
  const row = HEADERS[type].map(function (h) {
    const v = body[h];
    if (v === undefined || v === null) return '';
    return typeof v === 'string' ? v.slice(0, 45000) : v;
  });
  sheet_(type).appendRow(row);
}

function authorized_(token) {
  const expected = PropertiesService.getScriptProperties().getProperty('WRITE_TOKEN');
  return !!expected && token === expected;
}

function sheet_(name) {
  const sheetId = PropertiesService.getScriptProperties().getProperty('SHEET_ID');
  const ss = sheetId ? SpreadsheetApp.openById(sheetId) : SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(name);
  if (!sh) {
    sh = ss.insertSheet(name);
    sh.getRange('A:AF').setNumberFormat('@'); // 시각 문자열이 Date로 바뀌지 않게
    sh.appendRow(HEADERS[name]);
    sh.setFrozenRows(1);
  }
  return sh;
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
