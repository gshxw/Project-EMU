function updateMatPaths(directory)
    % Get current directory with proper file separator
    currentDir = [pwd filesep];
    
    % Get all .mat files
    files = dir(fullfile(directory, '*.mat'));
    
    for i = 1:length(files)
        filename = files(i).name;
        filepath = fullfile(directory, filename);
        
        try
            % Load entire .mat file
            data = load(filepath);
            fprintf('Processing %s\n', filename);
            
            % Check if PathName exists
            if isfield(data, 'PathName')
                fprintf('Found PathName in %s\n', filename);
                fprintf('Old PathName: %s\n', data.PathName);
                
                % Update PathName to current directory
                PathName = currentDir;  % Create new PathName variable
                
                % Save back to file, preserving all other variables
                save(filepath, 'PathName', '-append');
                fprintf('Updated PathName to: %s\n', currentDir);
            end
            
        catch ME
            fprintf('Error with file %s: %s\n', filename, ME.message);
        end
    end
end