clear all;
close all;
clc;

exp = '065';
FileNames = dir([exp '*_v23decomposed.mat']); %add *VL*_v23 or *VM*_v23 to target VL or VM, leave as *_v23 for both

%[FileName,PathName] = uigetfile({'*DECOMPOSED*.mat';'*_MUCLEANED.mat'},'Select the MATLAB Decomposed file');
% 
% FileName = '036_747_14_VL_5_v23decomposed.mat'

for i = 16:length(FileNames) % saved from last time
    FileName = FileNames(i).name
    i %current working file number


PathName = ['C:\Users\shawg\Ohio University Dropbox\Greg Shaw\Neuromuscular Physiology Lab\Motor Unit Cleaning\UNCODE 2\']; %%%%% change to current folder
%PathName = ['C:\Users\shawg\Ohio University Dropbox\Greg Shaw\Neuromuscular Physiology Lab\MFFD Shaw Thesis\To_Lucas\To_Lucas\']; %%%%% change to current folder


varlist = who;
varlist =strjoin(varlist','$|');
load([PathName,FileName],'-regexp','^(?!FileName$|PathName$).');
whos

pchanNM2(1,:)=[nan 1 2 3 4];
pchanNM2(2,:)=[16 8 7 6 5];
pchanNM2(3,:)=[15 14 13 12 11];
pchanNM2(4,:)=[19 18 17 9 10];
pchanNM2(5,:)=[20 21 22 23 24];
pchanNM2(6,:)=[28 29 30 31 32];
pchanNM2(7,:)=[25 26 27 33 34];
pchanNM2(8,:)=[35 36 37 38 39];
pchanNM2(9,:)=[45 46 47 48 40];
pchanNM2(10,:)=[44 43 42 41 49];
pchanNM2(11,:)=[54 53 52 51 50];
pchanNM2(12,:)=[55 56 64 63 62];
pchanNM2(13,:)=[57 58 59 60 61];

%load([PathName,FileName]);

try
load([PathName,FileName(1:end-18)]);
catch
    try
        load([PathName,FileName(1:end-23)]);
    catch
        load([PathName,FileName(1:end)]);
    end
end

% FORCE = [];
% 
% EMGRAW = EMG;
% FORCE = EMG(1,:);

EMGRAW = EMGall;
FORCE = Torque;

for ROW = 1:size(pchanNM2,1)
    for COL = 1:size(pchanNM2,2)
        if isnan(pchanNM2(ROW,COL))
            SIG1{ROW,COL} = [];
        else
            SIG1{ROW,COL} = EMGRAW(pchanNM2(ROW,COL),:);
        end    
    end
end
farce = -FORCE;
AUG_FORCE = ((farce/max(farce))*25)+20;
AUX = [AUG_FORCE',EMGRAW(1,:)'/std(EMGRAW(1,:))*10];


%cleanname = [FileName(1:end-4),'_MUCLEANED.mat']
DECOMPOSED.FIRSTTIME = 1;
whos
if isempty(dir([FileName(1:end-4),'_MUCLEANED.mat'])) == 0
    load([FileName(1:end-4),'_MUCLEANED.mat'])
    DECOMPOSED.FIRSTTIME = DECOMPOSED.FIRSTTIME+1;
    disp('Loaded MUCLEANED file')
else
%     load([FileName(1:end-4),'_MUCLEANED.mat'])
%     DECOMPOSED.FIRSTTIME = DECOMPOSED.FIRSTTIME+1;
    save([PathName,FileName(1:end-4),'_MUCLEANED.mat'],'-v7.3','-nocompression');
end

DECOMPOSED.filename = [PathName,FileName(1:end-4),'_MUCLEANED.mat'];
DECOMPOSED.MUPulsesName = 'MUPulses';
DECOMPOSED.IPTsName = 'IPTs';
DECOMPOSED.SILName = 'SIL';
DECOMPOSED.EMGName = 'EMGRAW';
DECOMPOSED.SIGName = 'SIG1';
DECOMPOSED.FACTORName = 'FACTOR';
DECOMPOSED.PEREIGName = 'PEREIG';
DECOMPOSED.fsampName = 'fsamp';
DECOMPOSED.FREQName = 'FREQ';
DECOMPOSED.AUXName = 'AUX';
DECOMPOSED.SEGMENT = [0 length(EMGRAW)/fsamp];
DECOMPOSED.DMODE = 'LSD';
DECOMPOSED.DRMAX = 50; % shift redline threshold to 50 PPS
DECOMPOSED.LOCAL_OPT = 0;

%%%DECOMPOSED.FIRSTTIME = 2;
%%%DECOMPOSED.DRMAX = 50;

%FileName = FileNames(i).name

improve_decomposition_V31(DECOMPOSED);
end

