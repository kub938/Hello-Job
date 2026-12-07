/**
 * 코드베이스 맵 측정 데이터 저장소 (Google Apps Script + Google Sheets)
 *
 * 시트 (없으면 자동 생성)
 *   assignment : A/B 배정 결과 (이슈별 html / control)
 *   view       : HTML 열람 기록                 (브라우저, 토큰 없음)
 *   vote       : 도움됨/도움 안 됨/분석 오류 투표 (브라우저, 토큰 없음, 1인 1이슈 1표)
 *   manifest   : HTML이 가리킨 파일 목록        (HTML 생성 파이프라인)
 *   branch     : 브랜치 생성 시각               (GitHub Actions)
 *   result     : 이슈별 최종 측정 결과          (GitHub Actions)
 *
 * 설정: 프로젝트 설정 > 스크립트 속성에 WRITE_TOKEN 추가 (GitHub 시크릿 CODEBASE_MAP_TOKEN과 같은 값)
 * 배포: 배포 > 새 배포 > 웹 앱 / 실행: 나 / 액세스: 모든 사용자
 * 코드를 고친 뒤에는 배포 > 배포 관리 > 수정 > 새 버전 으로 다시 배포해야 반영된다.
 */

const HEADERS = {
  assignment: ['received_at', 'issue', 'group'],
  view: ['received_at', 'issue', 'viewer', 'page'],
  vote: ['received_at', 'issue', 'viewer', 'vote', 'reason'],
  manifest: ['received_at', 'issue', 'generated_at', 'files'],
  branch: ['received_at', 'issue', 'branch', 'created_by', 'created_at'],
  result: [
    'received_at', 'issue', 'ab_group', 'pr_number', 'pr_url', 'author', 'level', 'difficulty',
    'merged_at', 'html_viewed', 'first_viewed_at', 'author_vote',
    'branch_created_at', 'first_commit_at', 'lead_hours_business', 'lead_hours_wall',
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
  const known = HEADERS[type] || type === 'assign';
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
    if (type === 'assign') return json_(assign_(body.issue));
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

/**
 * A/B 배정 (블록 랜덤화, 블록 크기 2)
 * - 같은 이슈는 항상 같은 그룹을 돌려준다 (재시도해도 안전)
 * - 짝수 번째 이슈: 무작위, 홀수 번째 이슈: 직전과 반대 그룹
 *   -> 표본이 적어도 html / control 수가 항상 반반(차이 최대 1)으로 유지된다
 */
function assign_(issue) {
  const sh = sheet_('assignment');
  const values = sh.getDataRange().getValues();
  for (let i = 1; i < values.length; i++) {
    if (values[i][1] === issue) return { ok: true, issue: issue, group: values[i][2], existing: true };
  }
  const n = values.length - 1;
  let group;
  if (n % 2 === 0) {
    group = Math.random() < 0.5 ? 'html' : 'control';
  } else {
    group = values[values.length - 1][2] === 'html' ? 'control' : 'html';
  }
  append_('assignment', { received_at: new Date().toISOString(), issue: issue, group: group });
  return { ok: true, issue: issue, group: group, existing: false };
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
  ['issue', 'branch'].forEach(function (k) {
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
  const ss = SpreadsheetApp.getActiveSpreadsheet();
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
