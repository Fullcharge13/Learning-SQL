// 개발판 전용: data/reports.js를 그대로 import한다(tools/dev.py가 esbuild로 함께 묶음).
// 배포판(build.py)은 이 모듈을 빈 모듈로 바꿔 끼워, index.html에 보고서 내용이 들어가지 않게 한다(src/lessondev.js와 같음).
export async function loadDevReports() {
  return import("../data/reports.js");
}
