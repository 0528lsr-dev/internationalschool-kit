/* 학교별 자세한 정보 (2026-12-07~) — 사용자가 학교를 하나씩 꾸미기로 함. 키 = 학교 데이터의 sn.
   학비·입학 일정처럼 해마다 바뀌는 숫자는 반드시 asof(기준 학년도)와 '공식 홈페이지 확인' 문구를 같이 보여 준다.
   official: 학교 공식 홈페이지 / map: 지도 검색어 */
module.exports = {
  '채드윅송도': {
    asof: '2026~2027학년도',
    intro: '채드윅 송도국제학교(Chadwick International)는 인천 송도에 있는 국내 대표 국제학교입니다. 미국 채드윅 스쿨과 연계된 학교로, IB 교육과정으로 Pre-K부터 Grade 12까지 운영합니다.',
    basic: [['정식 명칭', 'Chadwick International'], ['위치', '인천 송도'], ['교육 과정', 'IB (미국 채드윅 스쿨 연계)'], ['교육 대상', 'Pre-K ~ Grade 12'], ['수업 언어', '영어'], ['학교 유형', '외국교육기관'], ['인증', 'WASC, IB']],
    divisions: [['Village School', 'Pre-K ~ G5'], ['Middle School', 'G6 ~ G8'], ['Upper School', 'G9 ~ G12']],
    programs: 'IB 교육과정 PYP · MYP · DP · CP',
    tuition: { rows: [['초등', '약 2,859만 원 + $16,230'], ['중등', '약 3,077만 원 + $17,420'], ['고등', '약 3,367만 원 + $19,090']],
      note: '원화와 달러를 함께 내는 구조이며, 입학금과 기타 비용이 따로 있습니다.' },
    admission: { rows: [['지원 시작', '2026년 11월 2일'], ['지원 마감', '2027년 1월 19일 정오'], ['평가', '서류, 학업 기록, 영어 능력, 입학 평가 및 면접']],
      note: 'G2~G5는 예상 결원이 매우 적습니다.', year: '2027~2028학년도 입학' },
    official: 'https://www.chadwickinternational.org/',
    map: 'Chadwick International Songdo Incheon',
    needs: ['IB 영어 및 Academic Writing', '영어 에세이 작성', '영어 독해 및 문해력', 'IB PYP·MYP·DP 과목별 학습', '발표 및 토론 수업', 'SAT 및 해외 대학 진학 준비'],
    needsNote: '채드윅 학생은 일반 영어회화와 다른 공부가 필요합니다. 단순 회화보다 IB 커리큘럼 이해와 영어로 하는 교과 공부가 중요합니다.',
    kw: ['채드윅 국제학교', '송도 채드윅', '송도 채드윅 학비', '채드윅 학비', '채드윅 입학조건', '채드윅 유치원', '채드윅 과외']
  }
};
