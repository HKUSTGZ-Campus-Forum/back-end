# Spring 2026–27 scheduler import / 春季排课数据

The 2026-12-25 SISN class quota and schedule snapshot for term 2630 contains 416 courses, 783 sections and 985 raw schedule rows. The scheduler stores 851 weekly meetings after expanding weekdays, grouping date ranges and ignoring 109 TBA rows. Eight other sections had no source schedules. Keep all 117 untimed sections without inventing times. This is a one-time import. It does not change the live feed or its timer.

数据来自学校 SISN 的 2630 学期快照。416 门课、783 个班别中有 666 个班别已排定时间。117 个班别待定，保留班别但不生成虚构课时。按关联号配对，9999 可独立选择。UFUG2602 的每个讲课班只能选其对应的 A 或 B 实验班。

## Approval and scope / 批准与范围

The operator approved the 2630 data plan in the UniKorn session on 2026-12-25, followed by explicit approval to publish the normalized timetable and the paired code release. This approval applies only to the reviewed snapshot pinned by revision 20261225_spring_2630. It does not authorize unrelated migrations or future refreshes.

先验证共享 dev，再发布到学校 prod_unikorn。按公开目录试导，开发库 courses 新增 102 条、复用 314 条，学校正式库新增 100 条、复用 316 条。仅补齐已有记录缺失的标识、学科和标题字段，保留已有非空值。AMAT2150 原记录保持 2 学分，春季开课记录使用 3 学分。新增 course_catalog_versions 和 course_offerings 各 416 条，course_sections 和 scheduler_sections 各 783 条，course_meetings 和 scheduler_lectures 各 851 条。不修改其他学期、个人数据、数据库结构或 CoursePlan。空白库不单独装载这份增量。

Local PostgreSQL 16 rehearsals with both public catalogs verified repeat execution, labels, term credits and 12 legal lecture/lab pairs. Require the deployment gates, including a verified pre-upgrade backup. A count or identity mismatch, partial data or competing snapshot aborts the transaction. Verify semester listing, search, pairing, site health and CoursePlan after activation. For a committed rollback, stop writes and restore the verified pre-import backup with the matching application release through the school runbook. Never downgrade a live timetable automatically.
