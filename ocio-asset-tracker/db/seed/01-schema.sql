-- OCIO Enterprise IT Asset Tracker: schema (DCDTI-STD-001 §7.4).
-- The deploy recreates the database from scratch whenever the schema or seed
-- changes, so anything typed into the app since the last change is lost.
SET NOCOUNT ON;
IF DB_ID(N'AssetTracker') IS NOT NULL
BEGIN
  ALTER DATABASE AssetTracker SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
  DROP DATABASE AssetTracker;
END
GO
CREATE DATABASE AssetTracker;
GO
USE AssetTracker;
GO
CREATE TABLE dbo.Employees (
  EmployeeId   INT IDENTITY PRIMARY KEY,
  FirstName    NVARCHAR(50)  NOT NULL,
  LastName     NVARCHAR(50)  NOT NULL,
  Email        NVARCHAR(120) NOT NULL UNIQUE,
  Org          NVARCHAR(10)  NOT NULL,   -- DCDTI-STD-001 org
  SubOrg       NVARCHAR(10)  NULL,       -- DCDTI-STD-001 sub_org
  JobTitle     NVARCHAR(120) NOT NULL,
  Location     NVARCHAR(80)  NULL
);
CREATE TABLE dbo.Assets (
  AssetId      INT IDENTITY PRIMARY KEY,
  AssetTag     NVARCHAR(20)  NOT NULL UNIQUE,
  Category     NVARCHAR(20)  NOT NULL,
  Manufacturer NVARCHAR(40)  NOT NULL,
  Model        NVARCHAR(60)  NOT NULL,
  SerialNumber NVARCHAR(30)  NOT NULL,
  Status       NVARCHAR(20)  NOT NULL,
  PurchaseDate DATE          NOT NULL,
  PurchaseCost DECIMAL(10,2) NOT NULL,
  Location     NVARCHAR(80)  NULL,
  Hostname     NVARCHAR(30)  NULL,
  Notes        NVARCHAR(400) NULL
);
CREATE TABLE dbo.Assignments (
  AssignmentId INT IDENTITY PRIMARY KEY,
  AssetId      INT NOT NULL REFERENCES dbo.Assets(AssetId),
  EmployeeId   INT NOT NULL REFERENCES dbo.Employees(EmployeeId),
  AssignedOn   DATE NOT NULL,
  ReturnedOn   DATE NULL,
  AssignedBy   INT NOT NULL REFERENCES dbo.Employees(EmployeeId),
  Notes        NVARCHAR(400) NULL
);
CREATE TABLE dbo.SoftwareLicenses (
  LicenseId       INT IDENTITY PRIMARY KEY,
  Product         NVARCHAR(80)  NOT NULL,
  Vendor          NVARCHAR(40)  NOT NULL,
  LicenseKey      NVARCHAR(60)  NOT NULL,  -- plain text: a deliberate DSPM finding
  Seats           INT NOT NULL,
  SeatsUsed       INT NOT NULL,
  ExpiresOn       DATE NOT NULL,
  CostCenter      NVARCHAR(20)  NOT NULL,
  OwnerEmployeeId INT NOT NULL REFERENCES dbo.Employees(EmployeeId)
);
CREATE TABLE dbo.AppUsers (
  UserId       INT IDENTITY PRIMARY KEY,
  Username     NVARCHAR(40) NOT NULL UNIQUE,
  PasswordHash CHAR(32)     NOT NULL,      -- unsalted MD5: deliberately weak
  Role         NVARCHAR(10) NOT NULL,      -- admin | clerk | viewer
  EmployeeId   INT NULL REFERENCES dbo.Employees(EmployeeId)
);
CREATE TABLE dbo.AssetNotes (
  NoteId    INT IDENTITY PRIMARY KEY,
  AssetId   INT NOT NULL REFERENCES dbo.Assets(AssetId),
  Author    NVARCHAR(40)   NOT NULL,
  Body      NVARCHAR(MAX)  NOT NULL,       -- rendered unencoded: stored XSS
  CreatedOn DATETIME2      NOT NULL DEFAULT SYSUTCDATETIME()
);
GO
