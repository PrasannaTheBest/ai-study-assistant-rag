# Database Management Systems

## Keys
A primary key is a column, or set of columns, that uniquely identifies each row and cannot be null. A foreign key is a column that refers to the primary key of another table and keeps the two tables consistent. A candidate key is any minimal set of columns that could serve as the primary key.

## Normalization
Normalization is the process of organising tables to reduce repeated data and avoid update problems. First normal form means every column holds a single value. Second normal form also removes partial dependency on part of a composite key. Third normal form also removes transitive dependency, where one non-key column depends on another.

## ACID properties
A transaction is a group of operations that must succeed or fail together. Atomicity means all steps happen or none do. Consistency means the database moves from one valid state to another. Isolation means concurrent transactions do not see each other's unfinished work. Durability means committed data survives a crash.

## Indexing
An index is a separate structure, usually a B+ tree, that lets the database find rows without scanning the whole table. Indexes speed up reads but slow down inserts and updates, because the index must be maintained too. A clustered index is an index that stores the table rows themselves in key order, so a table can have only one.

## Joins
An inner join is a join that returns only the rows that match in both tables. A left join is a join that returns every row from the left table, with nulls where the right table has no match. A self join is a join of a table with itself, for example to pair employees with their managers.
