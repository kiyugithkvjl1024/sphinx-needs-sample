function importSignals(requestPath, responsePath)
% 契約スタブ。JSON を読み、件数と信号一覧を JSON で返す。
% Simulink のデータディクショナリは操作しない。
input = fopen(requestPath, 'r', 'n', 'UTF-8');
if input < 0
    error('Demo:RequestUnavailable', 'Cannot read request JSON.');
end
closeInput = onCleanup(@() fclose(input));
request = jsondecode(fscanf(input, '%c'));

% セル配列で包み、0件と1件でも signals を JSON 配列として出力する。
signals = num2cell(request.signals);
response = struct('count', numel(signals), 'signals', {signals});
output = fopen(responsePath, 'w', 'n', 'UTF-8');
if output < 0
    error('Demo:ResponseUnavailable', 'Cannot write response JSON.');
end
closeOutput = onCleanup(@() fclose(output));
fprintf(output, '%s', jsonencode(response));
end
