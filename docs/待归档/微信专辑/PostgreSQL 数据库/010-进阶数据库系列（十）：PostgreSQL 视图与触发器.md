---
title: "进阶数据库系列（十）：PostgreSQL 视图与触发器"
author: "民工哥技术之路"
date: 2023-07-08
source: https://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541667&idx=2&sn=87d7ba41a52107c0e2fa63ad011b837f&chksm=e91846bfde6fcfa96d7e541258bb8cee1b166947cc50ede17c1d8d3694a45060ae1051a725d6#rd
tags: [wechat]
---
## 概述

视图（View）本质上是一个存储在数据库中的查询语句。视图本身不包含数据，也被称为虚拟表。 我们在创建视图时给它指定了一个名称，然后可以像表一样对其进行查询。

#### 优势

- 不保存数据，节省空间。
- 减少频繁调用 sql 的重复书写。
- 可控制数据访问，隐藏不想对外展示的数据。

#### 劣势

- 可能增加数据库压力，严重时会妨碍整个数据库的运行。（常见于复杂视图）

## 语法

### 创建视图

```
CREATE [ OR REPLACE ] [ TEMP | TEMPORARY ] [ RECURSIVE ] VIEW name [ ( column_name [, ...] ) ]
    [ WITH ( view_option_name [= view_option_value] [, ... ] ) ]
    AS query
    [ WITH [ CASCADED | LOCAL ] CHECK OPTION ]
```

```
CREATE VIEW：#定义一个查询的视图。

CREATE OR REPLACE VIEW：#如果已经存在一个同名视图，该视图会被替换（限制：只能在原视图基础上增加字段，不能减少字段,且增加字段顺序只能排在最后）。 

TEMPORARY|TEMP：#视图被创建为一个临时视图。在当前会话结束时会自动删掉。当临时视图存在时，具有相同名称的已有永久视图对当前会话不可见，除非用模式限定的名称引用它们。如果视图引用的任何表是临时的，视图将被创建为临时视图（不管有没有指定TEMPORARY）。  
RECURSIVE：创建一个递归视图。

name：#要创建的视图的名字（可以是模式限定的）。

column_name：#要用于视图列的名称列表，可选。如果没有给出，列名会根据查询推导。 

WITH ( view_option_name [= view_option_value] [, … ] )：#这个子句为视图指定一些可选的参数，支持下列参数：
check_option (enum)：#这个参数可以是 local 或者cascaded，并且它等效于指定 WITH [ CASCADED | LOCAL ] CHECK OPTION（见下文）。 可以使用 ALTER VIEW 在一个现有视图上修改这个选项。  

security_barrier (boolean)：#如果希望视图提供行级安全性，应该使用这个参数。

query：#提供视图的行和列的一个 SELECT 或者 VALUES 命令。  

WITH [ CASCADED | LOCAL ] CHECK OPTION：#这个选项控制自动可更新视图的行为。这个选项被指定时，将检查该视图上的 INSERT 和UPDATE 命令以确保新行满足视图的定义条件（也就是，将检查新行来确保通过视图能看到它们）。如果新行不满足条件，更新将被拒绝。如果没有指定 CHECK OPTION，会允许该视图上的 INSERT 和 UPDATE 命令创建通过该视图不可见的行。支持下列检查选项：
LOCAL：#只根据直接定义在该视图本身的条件检查新行。任何定义在底层基视图上的 条件都不会被检查（除非它们也指定了CHECK OPTION）。
CASCADED：#会根据该视图和所有底层基视图上的条件检查新行。如果 CHECK OPTION 被指定，并且没有指定 LOCAL 和 CASCADED，则会假定为 CASCADED。 CHECK OPTION 不应该和 [RECURSIVE]视图一起使用。注意，只有在自动可更新的、没有 NSTEAD OF 触发器或者 INSTEAD 规则的视图上才支持 CHECK OPTION。 如果一个自动可更新的视图被定义在一个具有 INSTEAD OF 触发器的基视图之上，那么 LOCAL CHECK OPTION 可以被用来检查该自动可更新的视图之上的条件，但具有 INSTEAD OF 触发器的基视图上的条件不会被检查（一个级联检查选项将不会级联到一个 触发器可更新的视图，并且任何直接定义在一个触发器可更新视图上的检查 选项将被忽略）。如果该视图或者任何基础关系具有导致 INSERT 或 UPDATE 命令被重写的 INSTEAD 规则，那么在被重写的查询中将忽略所有检查选项，包括任何来自于定义在带有 INSTEAD 规则的关系之上的自动可更新视图的检查。
```

#### 修改视图

```
ALTER VIEW [ IF EXISTS ] name ALTER [ COLUMN ] column_name SET DEFAULT expression
ALTER VIEW [ IF EXISTS ] name ALTER [ COLUMN ] column_name DROP DEFAULT
ALTER VIEW [ IF EXISTS ] name OWNER TO { new_owner | CURRENT_USER | SESSION_USER }
ALTER VIEW [ IF EXISTS ] name RENAME TO new_name
ALTER VIEW [ IF EXISTS ] name SET SCHEMA new_schema
ALTER VIEW [ IF EXISTS ] name SET ( view_option_name [= view_option_value] [, ... ] )
ALTER VIEW [ IF EXISTS ] name RESET ( view_option_name [, ... ] )
```

```
name：#一个现有视图的名称（可以是模式限定的）。
column_name：#现有列的名称。
new_column_name：#现有列的新名称。
IF EXISTS：#该视图不存在时不要抛出一个错误。这种情况下会发出一个提示。
SET/DROP DEFAULT：#这些形式为一个列设置或者移除默认值。对于任何在该视图上的 INSERT 或者 UPDATE 命令，一个视图列的默认值会在引用该视图的任何规则或触发器之前被替换进来。因此，该视图的默认值将会优先于来自底层关系的任何默认值。

new_owner：#该视图的新拥有者的用户名。  
new_name：#该视图的新名称。  
new_schema：#该视图的新模式。  
SET ( view_option_name [= view_option_value] [, … ] )/RESET ( view_option_name [, … ] )：#设置或者重置一个视图选项。当前支持的选项有： 
check_option (enum)：#更改该视图的检查选项。值必须是 local 或者 cascaded。  
security_barrier (boolean)：#更改该视图的安全屏障属性。值必须是一个布尔值，如 true 或者 false。
```

#### 删除视图

```
DROP VIEW [ IF EXISTS ] name [, ...] [ CASCADE | RESTRICT ]
```

```
IF EXISTS：#如果该视图不存在则不要抛出一个错误，而是发出一个提示。
name：#要移除的视图的名称（可以是模式限定的）。
CASCADE：#自动删除依赖于该视图的对象（例如其他视图），然后删除所有依赖于那些对象的对象。
RESTRICT：#如果有任何对象依赖于该视图，则拒绝删除它。这是默认值。
```

更多关于大数据 PostgreSQL 系列的学习文章，请参阅：[PostgreSQL 数据库](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2977746367114936326#wechat_redirect)，本系列持续更新中。

## 示例

#### 创建视图

```
--用下列三张基表构建包含员工姓名，工作，部门，隐藏薪资的视图
postgres=# select * from emp;
 employee_id | first_name | last_name |  email   | phone_number | hire_date  |   job_id   |  salary  | commission_pct | manager_id | department_id
-------------+------------+-----------+----------+--------------+------------+------------+----------+----------------+------------+---------------
         100 | Steven     | King      | SKING    | 515.123.4567 | 2003-06-17 | AD_PRES    | 24000.00 |                |            |            90
         101 | Neena      | Kochhar   | NKOCHHAR | 515.123.4568 | 2005-09-21 | AD_VP      | 17000.00 |                |        100 |            90
         102 | Lex        | De Haan   | LDEHAAN  | 515.123.4569 | 2001-01-13 | AD_VP      | 17000.00 |                |        100 |            90
         103 | Alexander  | Hunold    | AHUNOLD  | 590.423.4567 | 2006-01-03 | IT_PROG    |  9000.00 |                |        102 |            60
         104 | Bruce      | Ernst     | BERNST   | 590.423.4568 | 2007-05-21 | IT_PROG    |  6000.00 |                |        103 |            60
         105 | David      | Austin    | DAUSTIN  | 590.423.4569 | 2005-06-25 | IT_PROG    |  4800.00 |                |        103 |            60
         106 | Valli      | Pataballa | VPATABAL | 590.423.4560 | 2006-02-05 | IT_PROG    |  4800.00 |                |        103 |            60
         107 | Diana      | Lorentz   | DLORENTZ | 590.423.5567 | 2007-02-07 | IT_PROG    |  4200.00 |                |        103 |            60
         108 | Nancy      | Greenberg | NGREENBE | 515.124.4569 | 2002-08-17 | FI_MGR     | 12008.00 |                |        101 |           100
         109 | Daniel     | Faviet    | DFAVIET  | 515.124.4169 | 2002-08-16 | FI_ACCOUNT |  9000.00 |                |        108 |           100
(10 rows)

postgres=# select * from jobs;
   job_id   |            job_title            | min_salary | max_salary
------------+---------------------------------+------------+------------
 AD_PRES    | President                       |      20080 |      40000
 AD_VP      | Administration Vice President   |      15000 |      30000
 AD_ASST    | Administration Assistant        |       3000 |       6000
 FI_MGR     | Finance Manager                 |       8200 |      16000
 FI_ACCOUNT | Accountant                      |       4200 |       9000
 AC_MGR     | Accounting Manager              |       8200 |      16000
 AC_ACCOUNT | Public Accountant               |       4200 |       9000
 SA_MAN     | Sales Manager                   |      10000 |      20080
 SA_REP     | Sales Representative            |       6000 |      12008
 PU_MAN     | Purchasing Manager              |       8000 |      15000
 PU_CLERK   | Purchasing Clerk                |       2500 |       5500
 ST_MAN     | Stock Manager                   |       5500 |       8500
 ST_CLERK   | Stock Clerk                     |       2008 |       5000
 SH_CLERK   | Shipping Clerk                  |       2500 |       5500
 IT_PROG    | Programmer                      |       4000 |      10000
 MK_MAN     | Marketing Manager               |       9000 |      15000
 MK_REP     | Marketing Representative        |       4000 |       9000
 HR_REP     | Human Resources Representative  |       4000 |       9000
 PR_REP     | Public Relations Representative |       4500 |      10500
(19 rows)

postgres=# select * from dept;
 department_id | department_name
---------------+-----------------
             1 | Adminstration
             2 | Marketing
            30 | Purchasing
(3 rows)

--构建视图
postgres=# create or replace view emp_details_view
postgres-# as select
postgres-# e.employee_id,
postgres-# e.job_id,
postgres-# e.department_id,
postgres-# e.first_name,
postgres-# e.last_name,
postgres-# d.department_name,
postgres-# j.job_title
postgres-# from emp e
postgres-# join departments d on (e.department_id = d.department_id)
postgres-# join jobs j on (j.job_id = e.job_id);
CREATE VIEW
postgres=# select * from emp_details_view;
 employee_id |   job_id   | department_id | first_name | last_name | department_name |           job_title
-------------+------------+---------------+------------+-----------+-----------------+-------------------------------
         100 | AD_PRES    |            90 | Steven     | King      | Executive       | President
         101 | AD_VP      |            90 | Neena      | Kochhar   | Executive       | Administration Vice President
         102 | AD_VP      |            90 | Lex        | De Haan   | Executive       | Administration Vice President
         103 | IT_PROG    |            60 | Alexander  | Hunold    | IT              | Programmer
         104 | IT_PROG    |            60 | Bruce      | Ernst     | IT              | Programmer
         105 | IT_PROG    |            60 | David      | Austin    | IT              | Programmer
         106 | IT_PROG    |            60 | Valli      | Pataballa | IT              | Programmer
         107 | IT_PROG    |            60 | Diana      | Lorentz   | IT              | Programmer
         108 | FI_MGR     |           100 | Nancy      | Greenberg | Finance         | Finance Manager
         109 | FI_ACCOUNT |           100 | Daniel     | Faviet    | Finance         | Accountant
(10 rows)
```

#### 修改视图

```
--增加入职时间字段（字段顺序只能排在原视图末尾。其他修改原视图字段的操作，只能删除视图重新创建）
postgres=# create or replace view emp_details_view
postgres-# as select
postgres-# e.employee_id,
postgres-# e.job_id,
postgres-# e.department_id,
postgres-# e.first_name,
postgres-# e.last_name,
postgres-# d.department_name,
postgres-# j.job_title,
postgres-# e.hire_date
postgres-# from emp e
postgres-# join departments d on (e.department_id = d.department_id)
postgres-# join jobs j on (j.job_id = e.job_id);
CREATE VIEW
postgres=# select * from emp_details_view;
 employee_id |   job_id   | department_id | first_name | last_name | department_name |           job_title           | hire_date
-------------+------------+---------------+------------+-----------+-----------------+-------------------------------+------------
         100 | AD_PRES    |            90 | Steven     | King      | Executive       | President                     | 2003-06-17
         101 | AD_VP      |            90 | Neena      | Kochhar   | Executive       | Administration Vice President | 2005-09-21
         102 | AD_VP      |            90 | Lex        | De Haan   | Executive       | Administration Vice President | 2001-01-13
         103 | IT_PROG    |            60 | Alexander  | Hunold    | IT              | Programmer                    | 2006-01-03
         104 | IT_PROG    |            60 | Bruce      | Ernst     | IT              | Programmer                    | 2007-05-21
         105 | IT_PROG    |            60 | David      | Austin    | IT              | Programmer                    | 2005-06-25
         106 | IT_PROG    |            60 | Valli      | Pataballa | IT              | Programmer                    | 2006-02-05
         107 | IT_PROG    |            60 | Diana      | Lorentz   | IT              | Programmer                    | 2007-02-07
         108 | FI_MGR     |           100 | Nancy      | Greenberg | Finance         | Finance Manager               | 2002-08-17
         109 | FI_ACCOUNT |           100 | Daniel     | Faviet    | Finance         | Accountant                    | 2002-08-16
(10 rows)

--修改视图名
postgres=# \dv
              List of relations
 Schema |       Name       | Type |  Owner
--------+------------------+------+----------
 public | emp_details_view | view | postgres
(1 row)

postgres=# alter view if exists emp_details_view rename to emp_view;
ALTER VIEW
postgres=# \dv
          List of relations
 Schema |   Name   | Type |  Owner
--------+----------+------+----------
 public | emp_view | view | postgres
(1 row)

--由于历史原因，ALTER TABLE 也可以用于视图
postgres=# alter table if exists emp_view rename to emp_view2;
ALTER TABLE
postgres=# \dv
          List of relations
 Schema |   Name    | Type |  Owner
--------+-----------+------+----------
 public | emp_view2 | view | postgres
(1 row)
```

#### 删除视图

```
postgres=# drop view emp_view2;
DROP VIEW
```

更多关于大数据 PostgreSQL 系列的学习文章，请参阅：[PostgreSQL 数据库](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2977746367114936326#wechat_redirect)，本系列持续更新中。

## 可更新视图

如果一个视图满足以下条件，它就是自动可更新的：

- 在该视图的 FROM 列表中刚好只有一项，并且它必须是一个表或者另一个可更新视图。
- 视图定义的顶层不能包含 WITH、DISTINCT、GROUP BY、HAVING、LIMIT 或者 OFFSET 子句。
- 视图定义的顶层不能包含集合操作（UNION、 INTERSECT 或者 EXCEPT）。
- 视图的选择列表不能包含任何聚集、窗口函数或者集合返回函数。

一个更加复杂的不满足所有这些条件的视图默认是只读的：系统将不允许在该视图上的插入、更新或者删除。可以通过在该视图上创建一个 INSTEAD OF 触发器来获得可更新视图的效果，该触发器必须把该视图上的尝试的插入等转换成其他表上合适的动作。

#### 创建可更新视图

```
postgres=# create or replace view employees_it as
postgres-# select employee_id,
postgres-# first_name,
postgres-# last_name,
postgres-# email,
postgres-# phone_number,
postgres-# hire_date,
postgres-# job_id,manager_id,
postgres-# department_id
postgres-# from employees where department_id = 60;
CREATE VIEW
postgres=# select * from  employees_it;
 employee_id | first_name | last_name |  email   | phone_number | hire_date  | job_id  | manager_id | department_id
-------------+------------+-----------+----------+--------------+------------+---------+------------+---------------
         103 | Alexander  | Hunold    | AHUNOLD  | 590.423.4567 | 2006-01-03 | IT_PROG |        102 |            60
         104 | Bruce      | Ernst     | BERNST   | 590.423.4568 | 2007-05-21 | IT_PROG |        103 |            60
         105 | David      | Austin    | DAUSTIN  | 590.423.4569 | 2005-06-25 | IT_PROG |        103 |            60
         106 | Valli      | Pataballa | VPATABAL | 590.423.4560 | 2006-02-05 | IT_PROG |        103 |            60
         107 | Diana      | Lorentz   | DLORENTZ | 590.423.5567 | 2007-02-07 | IT_PROG |        103 |            60
(5 rows)

postgres=# insert into employees_it(employee_id, first_name, last_name, email, phone_number, hire_date, job_id,manager_id,department_id)values(207,'Tony','Dong','DONG','590.423.5568','2020-05-06','IT_PROG',
postgres(# 103,60);
INSERT 0 1
postgres=# select * from  employees_it;
 employee_id | first_name | last_name |  email   | phone_number | hire_date  | job_id  | manager_id | department_id
-------------+------------+-----------+----------+--------------+------------+---------+------------+---------------
         103 | Alexander  | Hunold    | AHUNOLD  | 590.423.4567 | 2006-01-03 | IT_PROG |        102 |            60
         104 | Bruce      | Ernst     | BERNST   | 590.423.4568 | 2007-05-21 | IT_PROG |        103 |            60
         105 | David      | Austin    | DAUSTIN  | 590.423.4569 | 2005-06-25 | IT_PROG |        103 |            60
         106 | Valli      | Pataballa | VPATABAL | 590.423.4560 | 2006-02-05 | IT_PROG |        103 |            60
         107 | Diana      | Lorentz   | DLORENTZ | 590.423.5567 | 2007-02-07 | IT_PROG |        103 |            60
         207 | Tony       | Dong      | DONG     | 590.423.5568 | 2020-05-06 | IT_PROG |        103 |            60
(6 rows)
```

#### 可更新视图数据“丢失”问题

```
--视图为部门 id 为 60 的数据，部门 id 为 80 的数据可插入成功，但查询不到
postgres=# insert into employees_it(employee_id, first_name, last_name, email, phone_number, hire_date, job_id,manager_id,department_id)values(2000,'Tony','ong','ong','590.423.5568','2020-05-06','IT_PROG',
103,80);
INSERT 0 1
postgres=# select * from  employees_it;
 employee_id | first_name | last_name |  email   | phone_number | hire_date  | job_id  | manager_id | department_id
-------------+------------+-----------+----------+--------------+------------+---------+------------+---------------
         103 | Alexander  | Hunold    | AHUNOLD  | 590.423.4567 | 2006-01-03 | IT_PROG |        102 |            60
         104 | Bruce      | Ernst     | BERNST   | 590.423.4568 | 2007-05-21 | IT_PROG |        103 |            60
         105 | David      | Austin    | DAUSTIN  | 590.423.4569 | 2005-06-25 | IT_PROG |        103 |            60
         106 | Valli      | Pataballa | VPATABAL | 590.423.4560 | 2006-02-05 | IT_PROG |        103 |            60
         107 | Diana      | Lorentz   | DLORENTZ | 590.423.5567 | 2007-02-07 | IT_PROG |        103 |            60
         207 | Tony       | Dong      | DONG     | 590.423.5568 | 2020-05-06 | IT_PROG |        103 |            60
(6 rows)
```

#### 约束检查避免数据“丢失”

```
--方式一：创建视图时带约束检查
postgres=# create or replace view employees_it as
postgres-# select employee_id,
postgres-# first_name,
postgres-# last_name,
postgres-# email,
postgres-# phone_number,
postgres-# hire_date,
postgres-# job_id,manager_id,
postgres-# department_id
postgres-# from employees
postgres-# where department_id = 60
postgres-# with check option;
CREATE VIEW

--方式二：创建视图后，修改视图增加约束检查
postgres=# alter view if exists employees_it set(check_option = local(employee_id = 60));
ALTER VIEW

--增加检查约束后，视图中不允许插入超出约束范围的数据
postgres=# insert into employees_it(employee_id, first_name, last_name, email, phone_number, hire_date, job_id,manager_id,department_id)values(2000,'Tony','ong','ong','590.423.5568','2020-05-06','IT_PROG',
103,80);
ERROR:  new row violates check option for view "employees_it"
DETAIL:  Failing row contains (2000, Tony, ong, ong, 590.423.5568, 2020-05-06, IT_PROG, null, null, 103, 80).
```

## PostgreSQL 触发器

#### 什么是触发器和触发器函数

触发器：一个触发器是一种声明，告诉数据库应该在执行特定的操作时执行特定的函数。

触发器函数：是指一个没有参数并且返回trigger类型的函数。

#### 创建触发器

创建一个触发器，使得每次该表有新数据insert时，其中的一个时间字段uptime自动变更为当前时间。

首先创建一个用于测试的数据表，SQL语句如下：

```
CREATE TABLE timedb (uid INTEGER,gid INTEGER,uptime timestamp with time zone);
```

创建一个自定义触发器函数，此函数的主要是为了更新当前时间。创建的SQL语句如下：

```
CREATE  FUNCTION func_timedb() RETURNS trigger AS $func_timedb$ 
    BEGIN
        If (TG_OP = 'UPDATE') THEN
            If NEW.uptime = OLD.uptime Then
                return null;
            END IF;
        END IF;
        update timedb set uptime = NOW() where uid = NEW.uid and gid = NEW.gid;
        return null;
    END;
$func_timedb$ LANGUAGE plpgsql;
```

创建触发器，SQL语句如下：

```
CREATE TRIGGER timedb _updateTime AFTER INSERT ON timedb
    FOR EACH ROW EXECUTE PROCEDURE func_timedb ();
```

下面开始检验触发器是否创建成功，插入数据，SQL语句如下：

```
INSERT INTO timedb VALUES(1,3);
-- 查询表中的数据，SQL语句如下：
SELECT * FROM timedb；
```

#### 查看和修改触发器

可在pgAdmin中操作

#### 触发器的使用

创建一个account表，然后创建一个触发器，用于检测表account的列name的插入数据是否为空。如果为空，将弹出错误提示。

首先创建用于测试的数据库，包含两个字段id和name，SQL语句如下：

```
CREATE TABLE account(
id int,
name char(20)
) ;
```

创建触发器函数，主要为了检测插入的name字段的数据是否为空，SQL语句如下：

```
CREATE FUNCTION account_stam() RETURNS trigger AS $account_stam$
    BEGIN
        IF NEW.name IS NULL THEN
            RAISE EXCEPTION 'name 字段不能为空值';
        END IF;
     END;
$account_stam$ LANGUAGE plpgsql;
```

创建一个BEFORE触发器，SQL语句如下：

```
CREATE TRIGGER account_stamp BEFORE INSERT ON account
FOR EACH ROW EXECUTE PROCEDURE account_stam();
```

触发器创建后，检测是否成功。插入数据，name字段为空数据，SQL语句如下。

```
INSERT INTO account VALUES(10);
```

#### 删除触发器

删除一个触发器，代码如下：

```
DROP TRIGGER timedb_updateTime ON timedb;
```

更多关于大数据 PostgreSQL 系列的学习文章，请参阅：[PostgreSQL 数据库](https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MzI0MDQ4MTM5NQ==&action=getalbum&album_id=2977746367114936326#wechat_redirect)，本系列持续更新中。

> *参考文章：https://xiaosonggong.blog.csdn.net/article/**details/129240381  https://cuiyonghua.blog.csdn.net/**article/details/106033459*

![](010-进阶数据库系列（十）：PostgreSQL 视图与触发器/img_001.jpeg)

[卸载 Navicat ！又一款更牛逼的数据库神器，太炸了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541650&idx=1&sn=ad3a9fc53436d6033d91d6b7fddb2bb8&chksm=e918468ede6fcf982d00b449f91e62273a276424c3c96e429c2cded2cb9e77bbd34962eabf11&scene=21#wechat_redirect)

[就在今天！国产操作系统迎来又一次重大突破](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541626&idx=1&sn=9f8affd8585a8218e472951faffbcf96&chksm=e9184666de6fcf7058a0bbbc3325c84439b9c470fee6a64ce74ac92c2f9088fd7d5dbd8a545e&scene=21#wechat_redirect)

[突发！美国将限制中国使用亚马逊、微软等云服务](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541586&idx=1&sn=8a24e8de6894f04044967d2acd942c4d&chksm=e918464ede6fcf583a33fd028a8cc0f4cd47efeeba74bd3319ff1fd04d2fe7650a1a16d53204&scene=21#wechat_redirect)

[这些爆火的国产软件，却被大众误以为是外国佬研发的](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541562&idx=1&sn=33153d6fce83beb55c6e928c93db18e3&chksm=e9184626de6fcf3058986d6cd97f3f86ae85b07fcad968845d448bca1b946c1530096d1b0183&scene=21#wechat_redirect)

[最值得加入的173家国企名单（含各企业薪资）](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541530&idx=1&sn=f9a63f70d41e63e1a54de89fb5bb1a33&chksm=e9184606de6fcf104fdca66e0ffa36abf0496fc33bd6cb9b93079cf76716dca6694ff373812f&scene=21#wechat_redirect)

[MySQL 被干败了！PostgreSQL 强势崛起](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541481&idx=1&sn=898758bb0b055c3a8f2cf0005c3ca1c2&chksm=e91847f5de6fcee39f33944596d2f588007719ca3a23e98ddaa30223d59c9e2b18a9f6f1882b&scene=21#wechat_redirect)~

[反超华为，中国第一大民企诞生了](http://mp.weixin.qq.com/s?__biz=MzI0MDQ4MTM5NQ==&mid=2247541471&idx=1&sn=53a697d0661b40f7b6d9b55f6857a96a&chksm=e91847c3de6fced5d4a7f5e7a6739804c80ff6973c0b1c98fa16725ccbd88a2e49c0c07ff83b&scene=21#wechat_redirect)！
